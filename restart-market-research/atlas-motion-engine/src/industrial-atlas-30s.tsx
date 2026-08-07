import React from 'react';
import {AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame} from 'remotion';

const NAVY = '#1b3145';
const PAPER = '#f1ebdc';
const TEAL = '#487c82';
const BRASS = '#b9904b';
const ORANGE = '#d86a36';
const RUST = '#9b513a';
const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};

type AssetName =
  | 'tower_frame' | 'coal_pile' | 'steel_ingot' | 'worker' | 'converter'
  | 'ladle' | 'bridge_truss' | 'rail_cart' | 'factory_stack' | 'city_block'
  | 'pouring_ladle_empty';

type PlateName = 'materials' | 'bessemer' | 'air_process' | 'time' | 'city' | 'workflow' | 'outcomes';

const assetUrl = (name: AssetName) => staticFile(
  name === 'pouring_ladle_empty'
    ? 'atlas/pouring_ladle_empty_layer_v1.png'
    : `atlas/${name}_layer.png`,
);

const plateUrl = (name: PlateName) => staticFile(`plates/master_${name}_atlas_v1.png`);

const Asset: React.FC<{
  name: AssetName;
  x: number;
  y: number;
  size: number;
  opacity?: number;
  transform?: string;
}> = ({name, x, y, size, opacity = 1, transform}) => (
  <image
    href={assetUrl(name)}
    x={x}
    y={y}
    width={size}
    height={size}
    opacity={opacity}
    transform={transform}
    preserveAspectRatio="xMidYMid meet"
  />
);

const Plate: React.FC<{
  name: PlateName;
  opacity: number;
  x?: number;
  y?: number;
  scale?: number;
}> = ({name, opacity, x = 0, y = 0, scale = 1}) => (
  <g transform={`translate(${x} ${y}) scale(${scale})`} opacity={opacity}>
    <image href={plateUrl(name)} x="0" y="0" width="1920" height="1078" preserveAspectRatio="xMidYMid slice" />
  </g>
);

const visible = (frame: number, start: number, end: number) =>
  interpolate(frame, [start, start + 6, end - 6, end], [0, 1, 1, 0], clamp);

const AtlasLabel: React.FC<{text: string; opacity: number}> = ({text, opacity}) => (
  <g opacity={opacity}>
    <rect x="100" y="86" width="540" height="76" rx="4" fill={PAPER} opacity="0.92" />
    <text x="126" y="136" fontFamily="sans-serif" fontSize="33" fontWeight="700" fill={NAVY} letterSpacing="3">{text}</text>
  </g>
);

const PaperBase: React.FC = () => (
  <>
    <rect width="1920" height="1080" fill={PAPER} />
    <path d="M0 870 L1920 870" stroke={NAVY} strokeWidth="7" opacity="0.26" />
    <path d="M0 914 L1920 914" stroke={NAVY} strokeWidth="4" opacity="0.18" />
    <path d="M70 960 L1850 960" stroke={TEAL} strokeWidth="34" opacity="0.08" />
    <path d="M122 260 H1790 M122 520 H1790" stroke={TEAL} strokeWidth="2" opacity="0.15" strokeDasharray="8 18" />
  </>
);

const BuildUp: React.FC<{frame: number}> = ({frame}) => {
  const start = 0;
  const end = 105;
  const alpha = visible(frame, start, end);
  const floors = Array.from({length: 7}, (_, index) => {
    const progress = interpolate(frame, [12 + index * 10, 22 + index * 10], [0, 1], clamp);
    return {index, progress};
  });
  return (
    <g opacity={alpha}>
      <Plate name="materials" opacity={0.18} x={interpolate(frame, [0, 105], [-35, 25], clamp)} scale={1.04} />
      <AtlasLabel text="STEEL: EXPENSIVE" opacity={alpha} />
      <Asset name="tower_frame" x={890} y={150} size={800} opacity={alpha} />
      {floors.map(({index, progress}) => (
        <path key={index} d={`M${1160 + index * 8} ${755 - index * 56} H1500`} stroke={ORANGE} strokeWidth="8" opacity={progress * 0.72} />
      ))}
      <Asset name="steel_ingot" x={535} y={600} size={290} opacity={interpolate(frame, [28, 68], [0, 1], clamp)} />
      <path d="M120 740 C400 685 620 705 795 760" stroke={ORANGE} strokeWidth="12" fill="none" opacity={interpolate(frame, [50, 102], [0, 0.8], clamp)} />
    </g>
  );
};

const Accumulate: React.FC<{frame: number}> = ({frame}) => {
  const start = 105;
  const end = 241;
  const alpha = visible(frame, start, end);
  const cartX = interpolate(frame, [110, 165, 225], [-330, 550, 780], clamp);
  const chunks = Array.from({length: 14}, (_, index) => {
    const progress = interpolate(frame, [128 + index * 4, 142 + index * 4], [0, 1], clamp);
    return {index, progress};
  });
  const workerX = interpolate(frame, [160, 218], [1450, 1160], clamp);
  return (
    <g opacity={alpha}>
      <Plate name="workflow" opacity={0.17} x={interpolate(frame, [105, 241], [35, -35], clamp)} scale={1.04} />
      <AtlasLabel text="TIME  •  COAL  •  LABOR" opacity={alpha} />
      <Asset name="rail_cart" x={cartX} y={515} size={510} opacity={alpha} />
      {chunks.map(({index, progress}) => {
        const row = Math.floor(index / 5);
        const col = index % 5;
        return <polygon key={index} opacity={progress} points={`${810 + col * 52},${730 - row * 42} ${845 + col * 52},${700 - row * 42} ${885 + col * 52},${730 - row * 42} ${855 + col * 52},${768 - row * 42}`} fill={NAVY} stroke={BRASS} strokeWidth="5" />;
      })}
      <Asset name="coal_pile" x={650} y={525} size={460} opacity={interpolate(frame, [126, 188], [0, 1], clamp)} />
      <Asset name="worker" x={workerX} y={440} size={470} opacity={alpha} />
      <Asset name="steel_ingot" x={1200} y={620} size={300} opacity={interpolate(frame, [183, 221], [0, 1], clamp)} />
    </g>
  );
};

const RevealMachine: React.FC<{frame: number}> = ({frame}) => {
  const start = 241;
  const end = 285;
  const alpha = visible(frame, start, end);
  const reveal = interpolate(frame, [244, 271], [0, 1], clamp);
  return (
    <g opacity={alpha}>
      <Plate name="bessemer" opacity={0.28} x={interpolate(frame, [241, 285], [-18, 18], clamp)} scale={1.03} />
      <AtlasLabel text="BESSEMER APPEARS" opacity={alpha} />
      <g clipPath="url(#reveal-machine)"><Asset name="converter" x={780} y={175} size={800} opacity={alpha} /></g>
      <clipPath id="reveal-machine"><rect x="760" y="150" width={900 * reveal} height="800" /></clipPath>
      <path d="M720 850 H1530" stroke={TEAL} strokeWidth="38" opacity="0.2" />
    </g>
  );
};

const Pour: React.FC<{frame: number}> = ({frame}) => {
  const start = 285;
  const end = 360;
  const alpha = visible(frame, start, end);
  const tilt = interpolate(frame, [285, 300, 315, 345, 359], [0, 0, -31, -31, 0], clamp);
  const stream = interpolate(frame, [311, 338, 352], [0, 1, 0.2], clamp);
  const vesselFill = interpolate(frame, [320, 347, 359], [0, 1, 1], clamp);
  return (
    <g opacity={alpha}>
      <Plate name="bessemer" opacity={0.24} x={interpolate(frame, [285, 360], [24, -24], clamp)} scale={1.04} />
      <AtlasLabel text="MOLTEN IRON POURS" opacity={alpha} />
      <Asset name="converter" x={1050} y={365} size={550} opacity={alpha} />
      <ellipse cx="1322" cy={692 - vesselFill * 106} rx="74" ry="20" fill={ORANGE} opacity={0.15 + vesselFill * 0.8} />
      <g transform={`rotate(${tilt} 885 485)`}>
        <Asset name="pouring_ladle_empty" x={590} y={190} size={610} opacity={alpha} transform="translate(1770 0) scale(-1 1)" />
      </g>
      <path d="M1002 407 C1060 445 1125 487 1210 532 C1255 556 1286 584 1310 620" fill="none" stroke={ORANGE} strokeWidth="28" strokeLinecap="round" strokeDasharray="440" strokeDashoffset={440 * (1 - stream)} opacity={stream} />
    </g>
  );
};

const FlowReact: React.FC<{frame: number}> = ({frame}) => {
  const start = 360;
  const end = 503;
  const alpha = visible(frame, start, end);
  const bubbles = Array.from({length: 15}, (_, index) => {
    const local = frame - start - index * 4;
    const p = ((local % 48) + 48) % 48 / 48;
    return {x: 1020 + (index % 4) * 58 + Math.sin(index * 3 + frame / 7) * 15, y: 760 - p * 330, opacity: local > 0 ? 0.85 * alpha : 0};
  });
  const heat = interpolate(frame, [405, 475], [0, 1], clamp);
  return (
    <g opacity={alpha}>
      <Plate name="air_process" opacity={0.20} x={interpolate(frame, [360, 503], [-32, 22], clamp)} scale={1.05} />
      <AtlasLabel text="AIR BLAST  →  REACTION" opacity={alpha} />
      <Asset name="converter" x={780} y={170} size={850} opacity={alpha} />
      <circle cx="1205" cy="760" r={95 + heat * 70} fill={ORANGE} opacity={0.12 + heat * 0.14} />
      <path d="M690 790 H960" stroke={TEAL} strokeWidth="38" strokeLinecap="round" />
      <path d="M690 790 H960" stroke={NAVY} strokeWidth="12" strokeLinecap="round" opacity="0.8" />
      {bubbles.map((bubble, index) => <circle key={index} cx={bubble.x} cy={bubble.y} r={7 + index % 3 * 3} fill={TEAL} opacity={bubble.opacity} />)}
      <rect x="1450" y={785 - heat * 260} width="54" height={heat * 260} fill={ORANGE} opacity="0.85" />
      <rect x="1450" y="525" width="54" height="260" fill="none" stroke={NAVY} strokeWidth="8" />
    </g>
  );
};

const CompressTime: React.FC<{frame: number}> = ({frame}) => {
  const start = 503;
  const end = 590;
  const alpha = visible(frame, start, end);
  const hand = interpolate(frame, [509, 570], [-90, 270], clamp);
  const longWidth = interpolate(frame, [512, 570], [710, 130], clamp);
  return (
    <g opacity={alpha}>
      <Plate name="time" opacity={0.2} x={interpolate(frame, [503, 590], [26, -16], clamp)} scale={1.03} />
      <AtlasLabel text="HOURS  →  MINUTES" opacity={alpha} />
      <Asset name="factory_stack" x={210} y={450} size={430} opacity={interpolate(frame, [505, 535], [0, 1], clamp)} />
      <Asset name="steel_ingot" x={650} y={680} size={210} opacity={interpolate(frame, [525, 570], [0, 1], clamp)} />
      <g transform="translate(1310 510)">
        <circle r="220" fill={PAPER} stroke={NAVY} strokeWidth="17" />
        {Array.from({length: 12}, (_, index) => <line key={index} x1="0" y1="-196" x2="0" y2="-165" stroke={NAVY} strokeWidth="10" transform={`rotate(${index * 30})`} />)}
        <line x1="0" y1="0" x2="0" y2="-150" stroke={ORANGE} strokeWidth="17" strokeLinecap="round" transform={`rotate(${hand})`} />
        <circle r="22" fill={NAVY} />
      </g>
      <rect x="180" y="665" width="720" height="36" rx="18" fill={BRASS} opacity="0.8" />
      <rect x="180" y="665" width={longWidth} height="36" rx="18" fill={TEAL} />
      <text x="180" y="628" fontFamily="sans-serif" fontSize="32" fill={NAVY}>process duration collapses</text>
    </g>
  );
};

const AssembleExpand: React.FC<{frame: number}> = ({frame}) => {
  const start = 590;
  const end = 908;
  const alpha = visible(frame, start, end);
  const rail = interpolate(frame, [600, 680], [0, 1], clamp);
  const truss = interpolate(frame, [655, 738], [0, 1], clamp);
  const floors = Array.from({length: 7}, (_, index) => interpolate(frame, [735 + index * 17, 753 + index * 17], [0, 1], clamp));
  return (
    <g opacity={alpha}>
      <Plate name="city" opacity={0.78} x={interpolate(frame, [590, 908], [-54, 30], clamp)} scale={1.04} />
      <rect width="1920" height="260" fill={PAPER} opacity="0.58" />
      <AtlasLabel text="RAIL  •  BRIDGE  •  CITY" opacity={alpha} />
      <path d="M120 850 C480 760 830 895 1690 690" stroke={NAVY} strokeWidth="25" fill="none" strokeDasharray="1840" strokeDashoffset={1840 * (1 - rail)} />
      <path d="M120 850 C480 760 830 895 1690 690" stroke={BRASS} strokeWidth="10" fill="none" strokeDasharray="1840" strokeDashoffset={1840 * (1 - rail)} />
      <g transform={`translate(550 390) scale(${truss})`} opacity={truss}><Asset name="bridge_truss" x={0} y={0} size={610} /></g>
      <Asset name="city_block" x={1240} y={260} size={580} opacity={floors[6]} />
      <Asset name="factory_stack" x={200} y={510} size={460} opacity={interpolate(frame, [792, 850], [0, 1], clamp)} />
      <Asset name="rail_cart" x={interpolate(frame, [600, 702], [-470, 1040], clamp)} y={590} size={360} opacity={rail} />
    </g>
  );
};

export const IndustrialAtlas30s: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: PAPER, overflow: 'hidden'}}>
      <Audio src={staticFile('audio/bessemer-full.mp3')} />
      <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
        <PaperBase />
        <BuildUp frame={frame} />
        <Accumulate frame={frame} />
        <RevealMachine frame={frame} />
        <Pour frame={frame} />
        <FlowReact frame={frame} />
        <CompressTime frame={frame} />
        <AssembleExpand frame={frame} />
      </svg>
    </AbsoluteFill>
  );
};
