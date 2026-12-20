import React from "react";
import { AbsoluteFill, Audio, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Backdrop, clamp } from "../Clientelisme/kit";
import { Camera, VerticalBackground, VerticalStage } from "../shared/vertical";
import {
  ABATTEMENT_DUR,
  AbattementScene,
  ENFANTS_DUR,
  EnfantsScene,
  EPARGNE_DUR,
  EpargneScene,
  VERSER_DUR,
  VerserScene,
  VISEE_DUR,
  ViseeScene,
  VOTE_DUR,
  VoteScene,
} from "./scenes";

// Voices generated with scripts/elevenlabs_tts.py from public/assurancevie/scenes.json.
const SCENES: { name: string; dur: number; voice: string; Comp: React.FC; cam: Camera }[] = [
  { name: "Visée", dur: VISEE_DUR, voice: "assurancevie/voix-01-visee.mp3", Comp: ViseeScene, cam: { w: 1100, cx: 960 } },
  { name: "Abattement", dur: ABATTEMENT_DUR, voice: "assurancevie/voix-02-abattement.mp3", Comp: AbattementScene, cam: { w: 1100, cx: 960 } },
  { name: "Enfants", dur: ENFANTS_DUR, voice: "assurancevie/voix-03-enfants.mp3", Comp: EnfantsScene, cam: { w: 1140, cx: 990 } },
  { name: "Vote", dur: VOTE_DUR, voice: "assurancevie/voix-04-vote.mp3", Comp: VoteScene, cam: { w: 1100, cx: 960 } },
  { name: "Épargne", dur: EPARGNE_DUR, voice: "assurancevie/voix-05-epargne.mp3", Comp: EpargneScene, cam: { w: 1100, cx: 960 } },
  { name: "Verser", dur: VERSER_DUR, voice: "assurancevie/voix-06-verser.mp3", Comp: VerserScene, cam: { w: 1140, cx: 970 } },
];

export const ASSURANCE_VIE_DURATION = SCENES.reduce((acc, s) => acc + s.dur, 0);

const Scenes: React.FC<{ vertical?: boolean }> = ({ vertical = false }) => {
  let from = 0;
  return (
    <>
      {SCENES.map(({ name, dur, voice, Comp, cam }) => {
        const start = from;
        from += dur;
        return (
          <Sequence key={name} name={name} from={start} durationInFrames={dur}>
            {vertical ? (
              <VerticalStage camera={cam}>
                <Comp />
              </VerticalStage>
            ) : (
              <Comp />
            )}
            <Audio src={staticFile(voice)} />
          </Sequence>
        );
      })}
    </>
  );
};

const EndFade: React.FC = () => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [ASSURANCE_VIE_DURATION - 20, ASSURANCE_VIE_DURATION], [0, 1], clamp);
  return <AbsoluteFill style={{ backgroundColor: "#07061f", opacity: o }} />;
};

// 9:16 for TikTok / YouTube Shorts (main format)
export const AssuranceVieShort: React.FC = () => (
  <AbsoluteFill>
    <VerticalBackground />
    <Scenes vertical />
    <EndFade />
  </AbsoluteFill>
);

// 16:9
export const AssuranceVie: React.FC = () => (
  <AbsoluteFill>
    <Backdrop />
    <Scenes />
    <EndFade />
  </AbsoluteFill>
);
