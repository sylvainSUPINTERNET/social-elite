import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { arc, clamp, COL, Coin, Critter, fontFamily, GROUND, Jar, useSceneFade } from "../Clientelisme/kit";
import { Zzz } from "../Carburant/props";
import { PollButton } from "../Italie/props";
import { Title } from "../shared/vertical";
import { Crosshair, Monument, Plate, VoteBoard } from "./props";

/* Timings: frames at 30 fps, synced to public/assurancevie/voix-0N-*.words.json. */

const hl = (s: string, color: string = COL.gold) => <span style={{ color, whiteSpace: "nowrap" }}>{s}</span>;

const useTitle = (delay = 2) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - delay, fps, config: { damping: 14 } });
};

const Label: React.FC<{
  x: number;
  y: number;
  size?: number;
  color?: string;
  o?: number;
  anchor?: "start" | "middle" | "end";
  children: React.ReactNode;
}> = ({ x, y, size = 40, color = "white", o = 1, anchor = "middle", children }) => (
  <text x={x} y={y} textAnchor={anchor} fontSize={size} fontFamily={fontFamily} fontWeight={800} fill={color} opacity={o}>
    {children}
  </text>
);

const Badge: React.FC<{ x: number; y: number; p: number; text: string; color?: string; rot?: number; w?: number; size?: number }> = ({
  x,
  y,
  p,
  text,
  color = COL.pink,
  rot = -5,
  w = 380,
  size = 46,
}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${p})`}>
    <rect x={-w / 2} y={-46} width={w} height={92} rx={46} fill={color} />
    <text y={17} textAnchor="middle" fontSize={size} fontFamily={fontFamily} fontWeight={800} fill="white">
      {text}
    </text>
  </g>
);

const Stamp: React.FC<{ x: number; y: number; p: number; text: string; color?: string; w?: number; rot?: number }> = ({
  x,
  y,
  p,
  text,
  color = COL.pink,
  w = 420,
  rot = -10,
}) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${2.2 - 1.2 * p})`} opacity={Math.min(1, p * 2)}>
    <rect x={-w / 2} y={-44} width={w} height={88} rx={14} fill={COL.ink} opacity={0.7} />
    <rect x={-w / 2} y={-44} width={w} height={88} rx={14} fill="none" stroke={color} strokeWidth={8} />
    <text y={16} textAnchor="middle" fontSize={44} fontFamily={fontFamily} fontWeight={800} fill={color}>
      {text}
    </text>
  </g>
);

const ME = COL.teal;

/* ------------------------------------------------------------------ */
/* 1. Ton assurance-vie visée                                          */
/* "toucher" f26, "placement préféré" f38 to f54, "l'assurance-vie"    */
/* f94, "presque personne n'en parle" f136 to f168                     */
/* ------------------------------------------------------------------ */

export const VISEE_DUR = 201;

export const ViseeScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const fade = useSceneFade(VISEE_DUR);

  const jar = spring({ frame: frame - 4, fps, config: { damping: 11 } });
  const senat = spring({ frame: frame - 8, fps, config: { damping: 11 } });
  const aimIn = spring({ frame: frame - 90, fps, config: { damping: 12 } });
  const aimX = interpolate(frame, [90, 120], [1320, 840], { ...clamp, easing: (x) => 1 - (1 - x) ** 3 });
  const lock = frame > 124 ? 1 + Math.sin(frame / 3) * 0.06 : 1;
  const plate = spring({ frame: frame - 94, fps, config: { damping: 10 } });

  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <svg width={1920} height={1080}>
        <Monument x={1310} y={GROUND} s={senat * 0.8} label="SÉNAT" />
        <Jar x={840} y={GROUND} s={jar * 0.8} fill={0.75} />
        <Plate x={840} y={GROUND - 340} text="Assurance-vie" w={300} s={plate} />
        <Critter x={560} y={GROUND} t={frame} color={ME} s={0.8} look={6}
          pop={spring({ frame: frame - 12, fps, config: { damping: 10 } })} mouth={frame > 94 ? "o" : "smile"} />
        {frame >= 90 && <Crosshair x={aimX} y={GROUND - 150} s={aimIn * lock * 0.95} />}
      </svg>
      <Title p={useTitle()}>Ton assurance-vie {hl("visée", COL.pink)}</Title>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 2. 100 000 € au lieu de 152 500                                     */
/* "chaque bénéficiaire" f24 to f31, "cent cinquante-deux mille cinq   */
/* cents" f72 to f106, "sans payer d'impôt" f125 to f138, "cent mille" */
/* f198 to f204                                                        */
/* ------------------------------------------------------------------ */

export const ABATTEMENT_DUR = 234;
const BAR_X = 1000;
const BAR_W = 240;
const PX = 3; // px per 1000 €
const BASE = GROUND - 30;

export const AbattementScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const fade = useSceneFade(ABATTEMENT_DUR);

  const grow = interpolate(frame, [66, 106], [0, 1], { ...clamp, easing: (x) => 1 - (1 - x) ** 3 });
  const cut = interpolate(frame, [190, 206], [0, 1], { ...clamp, easing: (x) => x * x });
  const shield = spring({ frame: frame - 125, fps, config: { damping: 10 } });
  const h = 152.5 * PX * grow;
  const keep = 100 * PX;
  const cutH = Math.max(0, h - keep);
  const yTop = BASE - h;
  const shown = Math.round(interpolate(frame, [66, 106, 190, 206], [0, 152500, 152500, 100000], clamp));

  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <svg width={1920} height={1080}>
        <ellipse cx={BAR_X} cy={BASE + 8} rx={170} ry={14} fill="#000" opacity={0.22} />
        <rect x={BAR_X - BAR_W / 2} y={BASE - Math.min(h, keep)} width={BAR_W} height={Math.min(h, keep)} fill={COL.green} />
        {cutH > 0 && (
          <g transform={`translate(${cut * 60} ${cut * 40}) rotate(${cut * 14} ${BAR_X + BAR_W / 2} ${BASE - keep})`} opacity={1 - cut * 0.75}>
            <rect x={BAR_X - BAR_W / 2} y={yTop} width={BAR_W} height={cutH} fill={cut > 0 ? COL.pink : COL.green} />
          </g>
        )}
        <rect x={BAR_X + 40} y={BASE - Math.min(h, keep)} width={BAR_W / 2 - 40} height={Math.min(h, keep)} fill="#000" opacity={0.12} />
        {cut > 0 && (
          <line x1={BAR_X - BAR_W / 2 - 30} x2={BAR_X + BAR_W / 2 + 30} y1={BASE - keep} y2={BASE - keep}
            stroke="white" strokeWidth={6} strokeDasharray="14 10" opacity={cut} />
        )}
        <Label x={BAR_X} y={BASE - (cut > 0 ? keep : h) - 34} size={60} color={cut > 0.5 ? COL.pink : COL.green} o={Math.min(1, grow * 2)}>
          {`${shown.toLocaleString("fr-FR").replace(/\s/g, " ")} €`}
        </Label>
        <Badge x={BAR_X} y={BASE + 70} p={shield} text="Sans impôt" color={COL.green} w={280} size={40} rot={0} />
        <Critter x={600} y={GROUND} t={frame} color={ME} s={0.85} look={6}
          pop={spring({ frame: frame - 20, fps, config: { damping: 10 } })} mouth={frame > 200 ? "sad" : "smile"} />
        <Label x={600} y={GROUND + 60} size={36} o={spring({ frame: frame - 24, fps, config: { damping: 12 } })}>Bénéficiaire</Label>
      </svg>
      <Title p={useTitle()}>{hl("100 000 €", COL.pink)} au lieu de 152 500</Title>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 3. 10 500 € de plus par enfant                                      */
/* "vingt pour cent de taxe" f29 to f48, "tes enfants" f74 to f79,     */
/* "dix mille cinq cents" f121 to f139, "Chacun" f188                  */
/* ------------------------------------------------------------------ */

export const ENFANTS_DUR = 225;
const KIDS = [{ x: 1130 }, { x: 1420 }];
const STREAM = new Array(10).fill(0).map((_, i) => 20 + i * 9);

export const EnfantsScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const fade = useSceneFade(ENFANTS_DUR);

  const pct = spring({ frame: frame - 29, fps, config: { damping: 8 } });
  const kids = [spring({ frame: frame - 72, fps, config: { damping: 10 } }), spring({ frame: frame - 80, fps, config: { damping: 10 } })];
  const tax1 = spring({ frame: frame - 121, fps, config: { damping: 9 } });
  const tax2 = spring({ frame: frame - 186, fps, config: { damping: 9 } });
  const JX = 600;
  const SX = 900;

  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <svg width={1920} height={1080}>
        <Jar x={JX} y={GROUND} s={0.6} fill={0.7} />
        <Monument x={SX} y={GROUND - 300} s={0.45} label="ÉTAT" />
        {/* coins leave the jar; one in five is caught by the State */}
        {STREAM.map((d, i) => {
          const t = interpolate(frame, [d, d + 26], [0, 1], clamp);
          if (t <= 0 || t >= 1) return null;
          const taxed = i % 5 === 2;
          const kid = KIDS[i % 2];
          const p = taxed ? arc(t, JX, GROUND - 230, SX, GROUND - 380, 160) : arc(t, JX, GROUND - 230, kid.x, GROUND - 160, 230);
          return <Coin key={i} x={p.x} y={p.y} s={0.9} r={t * 540} />;
        })}
        <Badge x={SX} y={GROUND - 520} p={pct} text="20 % de taxe" w={300} size={40} />
        {KIDS.map((k, i) => (
          <g key={i}>
            <Critter x={k.x} y={GROUND} t={frame + i * 9} color={i ? COL.orange : COL.gold} s={0.62} look={-6} pop={kids[i]}
              mouth={(i === 0 ? tax1 : tax2) > 0.5 ? "sad" : "smile"} />
            <g transform={`translate(${k.x} ${GROUND - 200}) scale(${i === 0 ? tax1 : tax2})`}>
              <Label x={0} y={0} size={42} color={COL.pink}>−10 500 €</Label>
            </g>
          </g>
        ))}
        <Label x={(KIDS[0].x + KIDS[1].x) / 2} y={GROUND + 60} size={38} o={kids[1]}>Tes enfants</Label>
      </svg>
      <Title p={useTitle()}>{hl("10 500 €", COL.pink)} de plus par enfant</Title>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 4. Voté au Sénat                                                    */
/* "voté" f28, "vingt-cinq novembre" f41 to f55, "contre l'avis du     */
/* gouvernement" f79 to f97, "Rien n'est encore définitif" f130 to     */
/* f149, "prochains jours" f204 to f214                                */
/* ------------------------------------------------------------------ */

export const VOTE_DUR = 244;

export const VoteScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const fade = useSceneFade(VOTE_DUR);

  const board = spring({ frame: frame - 10, fps, config: { damping: 11 } });
  const bars = interpolate(frame, [24, 60], [0, 1], { ...clamp, easing: (x) => 1 - (1 - x) ** 3 });
  const date = spring({ frame: frame - 41, fps, config: { damping: 10 } });
  const govNo = spring({ frame: frame - 82, fps, config: { damping: 9 } });
  const pending = spring({ frame: frame - 140, fps, config: { damping: 9, mass: 0.6 } });
  const next = spring({ frame: frame - 200, fps, config: { damping: 9 } });
  const shake = frame > 82 && frame < 130 ? Math.sin(frame / 2) * 8 : 0;

  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <svg width={1920} height={1080}>
        <Monument x={1260} y={GROUND} s={0.8} label="SÉNAT" />
        <VoteBoard x={1000} y={GROUND - 520} s={board} p={bars} yes={178} no={166} />
        <Badge x={1300} y={GROUND - 700} p={date} text="25 novembre" color={COL.box} w={300} size={40} rot={4} />

        <g transform={`translate(${shake} 0)`}>
          <Critter x={620} y={GROUND} t={frame} color={COL.purple} s={0.85} tie look={6}
            pop={spring({ frame: frame - 76, fps, config: { damping: 10 } })} mouth={frame > 82 ? "sad" : "smile"} />
        </g>
        <Label x={620} y={GROUND + 60} size={36} o={govNo}>Gouvernement</Label>
        <g transform={`translate(620 ${GROUND - 250}) scale(${govNo})`}>
          <circle r={50} fill={COL.pink} />
          <path d="M -22 -22 L 22 22 M 22 -22 L -22 22" stroke="white" strokeWidth={12} strokeLinecap="round" />
        </g>

        {frame >= 140 && <Stamp x={1000} y={GROUND - 520} p={pending} text="PAS DÉFINITIF" w={440} color={COL.gold} />}
        <Badge x={1000} y={GROUND - 260} p={next} text="Vote final : 9 décembre" color={COL.pink} w={480} size={38} rot={-3} />
      </svg>
      <Title p={useTitle()}>Voté au {hl("Sénat")}</Title>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 5. L'État cherche l'argent                                          */
/* "court d'argent" f65 to f68, "va le chercher" f92 to f101,          */
/* "là où il dort" f113 to f126, "Dans ton épargne" f149 to f158       */
/* ------------------------------------------------------------------ */

export const EPARGNE_DUR = 196;
const SUCK = new Array(9).fill(0).map((_, i) => 150 + i * 4);

export const EpargneScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const fade = useSceneFade(EPARGNE_DUR);

  const state = spring({ frame: frame - 2, fps, config: { damping: 11 } });
  const empty = spring({ frame: frame - 62, fps, config: { damping: 9 } });
  const walk = interpolate(frame, [92, 128], [0, 1], { ...clamp, easing: (x) => x * x * (3 - 2 * x) });
  const jarIn = spring({ frame: frame - 100, fps, config: { damping: 11 } });
  const drain = interpolate(frame, [150, 190], [0.8, 0.25], clamp);
  const asleep = frame < 150;
  const JX = 1300;
  const TX = 620;

  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <svg width={1920} height={1080}>
        <Monument x={TX} y={GROUND} s={state * 0.8} label="ÉTAT" />
        <Badge x={TX} y={GROUND - 380} p={empty} text="Caisses vides" color={COL.pink} w={320} size={40} />
        <Jar x={JX} y={GROUND} s={jarIn * 0.7} fill={drain} />
        <Plate x={JX} y={GROUND - 300} text="Ton épargne" w={260} s={jarIn} />
        {asleep && jarIn > 0.5 && <Zzz x={JX + 80} y={GROUND - 340} t={frame} />}
        {SUCK.map((d, i) => {
          const t = interpolate(frame, [d, d + 22], [0, 1], clamp);
          if (t <= 0 || t >= 1) return null;
          const p = arc(t, JX, GROUND - 260, TX, GROUND - 200, 220);
          return <Coin key={i} x={p.x} y={p.y} s={1} r={t * 540} />;
        })}
        <Critter x={TX + 230 + walk * 300} y={GROUND} t={frame} color={COL.purple} s={0.8} tie look={8}
          pop={spring({ frame: frame - 6, fps, config: { damping: 10 } })} hop={walk > 0 && walk < 1 ? 1 : 0}
          mouth={frame > 150 ? "grin" : "o"} />
      </svg>
      <Title p={useTitle()}>L'État cherche {hl("l'argent")}</Title>
    </AbsoluteFill>
  );
};

/* ------------------------------------------------------------------ */
/* 6. Tu continues à verser ?                                          */
/* "avant deux mille vingt-sept" f25 to f41, "pas concernées" f72 to   */
/* f77, "tu continues à verser" f120 to f140, "ou tu attends" f158     */
/* ------------------------------------------------------------------ */

export const VERSER_DUR = 207;

export const VerserScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const fade = useSceneFade(VERSER_DUR, 18);

  const before = spring({ frame: frame - 25, fps, config: { damping: 10 } });
  const ok = spring({ frame: frame - 72, fps, config: { damping: 8 } });
  const b1 = spring({ frame: frame - 122, fps, config: { damping: 9 } });
  const b2 = spring({ frame: frame - 160, fps, config: { damping: 9 } });
  const hesit = Math.sin(frame / 8) * (frame > 120 ? 40 : 0);

  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <svg width={1920} height={1080}>
        <Jar x={960} y={GROUND} s={0.7} fill={0.6} />
        <g transform={`translate(960 ${GROUND - 600}) scale(${before})`}>
          <rect x={-250} y={-50} width={500} height={100} rx={20} fill="#f4f1ff" />
          <text y={16} textAnchor="middle" fontSize={40} fontFamily={fontFamily} fontWeight={800} fill={COL.ink}>Versé avant 2027</text>
        </g>
        <Badge x={960} y={GROUND - 480} p={ok} text="Pas concerné" color={COL.green} w={320} size={40} rot={-4} />
        <Critter x={620} y={GROUND} t={frame} color={ME} s={0.85} look={6}
          pop={spring({ frame: frame - 6, fps, config: { damping: 10 } })} mouth={frame > 120 ? "o" : "smile"} />
        {frame > 110 && <Coin x={770 + hesit} y={GROUND - 200} s={1.4} r={frame * 4} />}
        <PollButton x={700} y={GROUND - 320} s={b1 * 0.9} text="JE VERSE" color={COL.green} w={340} />
        <PollButton x={1240} y={GROUND - 320} s={b2 * 0.9} text="J'ATTENDS" color={COL.pink} w={360} />
      </svg>
      <Title p={useTitle()}>Tu continues à {hl("verser ?")}</Title>
    </AbsoluteFill>
  );
};
