import React from 'react';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

const NAVY = '#1b3145';
const PAPER = '#f1ebdc';
const TEAL = '#487c82';
const BRASS = '#b9904b';
const ORANGE = '#d86a36';

export const PourMoltenIron: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const second = frame / fps;
  const tilt = interpolate(frame, [0, 15, 30, 60, 75], [0, 0, -31, -31, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const ladleX = interpolate(frame, [0, 20, 68, 75], [650, 790, 790, 920], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const pour = interpolate(frame, [18, 31, 57, 68], [0, 0, 1, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const fill = 1 - pour * 0.82;
  const streamLength = interpolate(frame, [26, 55, 68], [0, 1, 0.2], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const vesselFill = interpolate(frame, [35, 62, 75], [0, 1, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const glow = interpolate(frame, [38, 60, 75], [0, 0.9, 0.4], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const particles = Array.from({length: 9}, (_, index) => {
    const start = 42 + index * 2;
    const progress = interpolate(frame, [start, start + 24], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
    return {
      x: 1202 + index * 15 + Math.sin(second * 7 + index) * 20,
      y: 690 - progress * (80 + index * 10),
      opacity: progress > 0 && progress < 1 ? 0.75 : 0,
      radius: 5 + (index % 3) * 2,
    };
  });

  return (
    <AbsoluteFill style={{background: PAPER, overflow: 'hidden'}}>
      <Audio src={staticFile('audio/pour-molten-iron.mp3')} />
      <div style={{position: 'absolute', inset: 0, opacity: 0.35, backgroundImage: 'radial-gradient(#b7a98a 0.65px, transparent 0.75px)', backgroundSize: '11px 11px'}} />
      <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
        <path d="M0 840 L1920 840" stroke={NAVY} strokeWidth="7" opacity="0.45" />
        <path d="M0 882 L1920 882" stroke={NAVY} strokeWidth="4" opacity="0.28" />
        <path d="M90 895 L1830 895" stroke={TEAL} strokeWidth="18" opacity="0.14" />

        <text x="110" y="150" fill={NAVY} fontFamily="sans-serif" fontSize="43" fontWeight="700" letterSpacing="4">MOLTEN IRON</text>
        <text x="112" y="198" fill={NAVY} fontFamily="sans-serif" fontSize="25" opacity="0.65">LADLE TILTS → STREAM FORMS → VESSEL FILLS</text>

        <g transform="translate(1110 490)">
          <ellipse cx="150" cy="335" rx="205" ry="50" fill={TEAL} opacity="0.18" />
          <path d="M55 60 H245 L285 310 Q150 390 15 310 Z" fill={BRASS} stroke={NAVY} strokeWidth="13" />
          <path d="M75 82 H225 L245 135 H55 Z" fill={NAVY} />
          <rect x="72" y={270 - vesselFill * 120} width="156" height={vesselFill * 120} fill={ORANGE} opacity={0.72} />
          <ellipse cx="150" cy={270 - vesselFill * 120} rx="78" ry="23" fill={ORANGE} opacity={0.9} />
          <circle cx="150" cy="245" r={95 + glow * 55} fill={ORANGE} opacity={glow * 0.12} />
          <path d="M92 343 H208" stroke={NAVY} strokeWidth="12" />
          <path d="M65 333 V385 M235 333 V385" stroke={NAVY} strokeWidth="12" />
        </g>

        <g transform={`translate(${ladleX} 250) rotate(${tilt} 185 170)`}>
          <path d="M35 155 H280 L242 310 H78 Z" fill={BRASS} stroke={NAVY} strokeWidth="13" />
          <path d="M54 168 H262 L244 215 H72 Z" fill={NAVY} />
          <path d={`M76 182 H240 L226 ${182 + 46 * fill} H90 Z`} fill={ORANGE} opacity="0.95" />
          <path d="M278 205 H440" stroke={NAVY} strokeWidth="34" strokeLinecap="round" />
          <path d="M278 205 H440" stroke={BRASS} strokeWidth="19" strokeLinecap="round" />
          <circle cx="55" cy="315" r="22" fill={TEAL} stroke={NAVY} strokeWidth="10" />
          <path d="M35 155 H280" stroke={NAVY} strokeWidth="14" />
        </g>

        <path d="M1015 506 C1050 575 1110 625 1247 742" fill="none" stroke={ORANGE} strokeWidth="30" strokeLinecap="round" strokeDasharray="360" strokeDashoffset={360 * (1 - streamLength)} opacity={streamLength} />
        <path d="M1015 506 C1050 575 1110 625 1247 742" fill="none" stroke="#f3b34f" strokeWidth="9" strokeLinecap="round" strokeDasharray="360" strokeDashoffset={360 * (1 - streamLength)} opacity={streamLength} />

        {particles.map((particle, index) => (
          <circle key={index} cx={particle.x} cy={particle.y} r={particle.radius} fill={ORANGE} opacity={particle.opacity} />
        ))}
      </svg>
    </AbsoluteFill>
  );
};
