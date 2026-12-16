import React from "react";
import { COL, fontFamily } from "../Clientelisme/kit";

const T: React.FC<{ x?: number; y: number; size: number; fill?: string; anchor?: "start" | "middle" | "end"; children: React.ReactNode }> = ({
  x = 0,
  y,
  size,
  fill = "white",
  anchor = "middle",
  children,
}) => (
  <text x={x} y={y} textAnchor={anchor} fontSize={size} fontFamily={fontFamily} fontWeight={800} fill={fill}>
    {children}
  </text>
);

/* Columned public building with a label (SÉNAT, ÉTAT). Origin: bottom center. */
export const Monument: React.FC<{ x: number; y: number; s?: number; label: string; roof?: string }> = ({ x, y, s = 1, label, roof = COL.box }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <ellipse rx={190} ry={16} fill="#000" opacity={0.22} />
    <rect x={-170} y={-30} width={340} height={30} rx={4} fill={COL.boxLight} />
    {[-120, -40, 40, 120].map((cx) => (
      <g key={cx}>
        <rect x={cx - 18} y={-220} width={36} height={190} fill="#f4f1ff" />
        <rect x={cx + 4} y={-220} width={14} height={190} fill="#000" opacity={0.08} />
      </g>
    ))}
    <rect x={-170} y={-246} width={340} height={30} rx={4} fill={COL.boxLight} />
    <path d="M -180 -246 L 0 -330 L 180 -246 Z" fill={roof} />
    <T y={-262} size={label.length > 5 ? 34 : 40}>{label}</T>
  </g>
);

/* Sniper-style crosshair. Origin: center. */
export const Crosshair: React.FC<{ x: number; y: number; s?: number; r?: number; color?: string }> = ({ x, y, s = 1, r = 0, color = COL.pink }) => (
  <g transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`} stroke={color} strokeWidth={10} fill="none" strokeLinecap="round">
    <circle r={120} />
    <circle r={60} strokeWidth={6} opacity={0.6} />
    <line x1={-160} x2={-80} y1={0} y2={0} />
    <line x1={80} x2={160} y1={0} y2={0} />
    <line y1={-160} y2={-80} x1={0} x2={0} />
    <line y1={80} y2={160} x1={0} x2={0} />
    <circle r={8} fill={color} stroke="none" />
  </g>
);

/* Label plate under a jar. Origin: center. */
export const Plate: React.FC<{ x: number; y: number; text: string; color?: string; w?: number; s?: number }> = ({ x, y, text, color = COL.box, w = 300, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-w / 2} y={-30} width={w} height={60} rx={14} fill={color} />
    <T y={12} size={32}>{text}</T>
  </g>
);

/* Vote result board. Origin: center. p reveals the bars. */
export const VoteBoard: React.FC<{ x: number; y: number; s?: number; p: number; yes: number; no: number }> = ({ x, y, s = 1, p, yes, no }) => {
  const max = Math.max(yes, no);
  const W = 300;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <rect x={-230} y={-130} width={460} height={260} rx={24} fill={COL.ink} stroke={COL.boxLight} strokeWidth={6} />
      {[
        { v: yes, label: "POUR", col: COL.green, y: -50 },
        { v: no, label: "CONTRE", col: COL.pink, y: 50 },
      ].map((r) => (
        <g key={r.label}>
          <T x={-200} y={r.y - 18} size={28} anchor="start">{r.label}</T>
          <rect x={-200} y={r.y - 6} width={W * (r.v / max) * p} height={36} rx={10} fill={r.col} />
          <T x={200} y={r.y + 24} size={40} fill={r.col} anchor="end">{Math.round(r.v * p)}</T>
        </g>
      ))}
    </g>
  );
};
