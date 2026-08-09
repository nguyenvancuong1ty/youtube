import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {DEFAULT_MOTION_PLAN, type MotionPlan} from './motion-plan';

export type OceanShotProps = {
  shotId: string;
  mode: '2p5d_broll' | 'infographic' | 'still_motion';
  voiceText: string;
  visualAction: string;
  hudGraphic: string;
  targetDuration: number;
  characterUrl?: string;
  sharkUrl?: string;
  plateUrl?: string | null;
  motionPlan?: MotionPlan;
};

const NAVY = '#031426';
const OCEAN = '#075985';
const CYAN = '#22d3ee';
const ORANGE = '#fb923c';
const PAPER = '#e0f2fe';

const clipText = (text: string, max = 92) => text.length > max ? `${text.slice(0, max - 1)}...` : text;

const Frame: React.FC<{shotId: string; showChrome?: boolean; children: React.ReactNode}> = ({shotId, showChrome = true, children}) => (
  <AbsoluteFill style={{background: NAVY, color: PAPER, fontFamily: 'Arial, sans-serif', overflow: 'hidden'}}>
    {showChrome ? <>
      <div style={{position: 'absolute', inset: 34, border: `2px solid ${CYAN}`, opacity: 0.52}} />
      <div style={{position: 'absolute', top: 58, left: 76, color: CYAN, fontSize: 27, fontWeight: 700, letterSpacing: 3}}>{shotId}</div>
      <div style={{position: 'absolute', top: 62, right: 76, color: PAPER, fontSize: 20, opacity: 0.72}}>OCEAN SURVIVAL / REMOTION</div>
    </> : null}
    {children}
  </AbsoluteFill>
);

const OceanWaves: React.FC<{frame: number}> = ({frame}) => {
  const drift = (frame * 9) % 360;
  return (
    <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
      <rect width="1920" height="1080" fill={OCEAN} />
      {[0, 1, 2, 3].map((index) => (
        <path
          key={index}
          d={`M-180 ${610 + index * 108} C 220 ${520 + index * 92} 510 ${770 + index * 62} 900 ${650 + index * 76} S 1500 ${500 + index * 88} 2100 ${650 + index * 64}`}
          fill="none"
          stroke={index === 0 ? CYAN : '#bae6fd'}
          strokeWidth={index === 0 ? 22 : 12}
          opacity={0.32 - index * 0.045}
          strokeDasharray="115 48"
          strokeDashoffset={drift + index * 80}
        />
      ))}
      <circle cx="1640" cy="216" r="82" fill="#fde68a" opacity="0.92" />
    </svg>
  );
};

const Broll: React.FC<{props: OceanShotProps; frame: number}> = ({props, frame}) => {
  const {fps} = useVideoConfig();
  const plan = props.motionPlan ?? DEFAULT_MOTION_PLAN;
  const isFall = plan.preset === 'subject_fall_impact';
  const isFloat = plan.preset === 'subject_float_idle';
  const isReaction = plan.preset === 'subject_reaction_punch';
  const arrival = spring({frame, fps, config: {damping: 18, stiffness: 90}});
  const impactFrame = Math.max(1, Math.round(fps * props.targetDuration * 0.62));
  const impact = spring({frame: Math.max(0, frame - impactFrame), fps, config: {damping: 12, stiffness: 170}});
  const bob = isFall
    ? (frame >= impactFrame ? Math.sin((frame - impactFrame) / 8) * 13 : 0)
    : Math.sin(frame / 8) * (isFloat ? 17 : 13);
  const characterX = isFall || isFloat ? 166 : interpolate(arrival, [0, 1], [-620, 166]);
  const characterY = isFall ? interpolate(frame, [0, impactFrame], [-820, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 0;
  const characterScale = isFall && frame >= impactFrame ? interpolate(impact, [0, 1], [1.08, 1], {extrapolateRight: 'clamp'}) : isReaction ? interpolate(arrival, [0, 1], [0.94, 1.04]) : 1;
  const plateScale = interpolate(frame, [0, Math.max(1, fps * props.targetDuration)], [1.06, 1.16], {extrapolateRight: 'clamp'});
  const plateX = interpolate(frame, [0, Math.max(1, fps * props.targetDuration)], [-22, -62], {extrapolateRight: 'clamp'});
  const splashOpacity = isFall ? interpolate(frame, [impactFrame, impactFrame + Math.round(fps * 0.25)], [0.75, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 0;
  return (
    <>
      {props.plateUrl ? (
        <Img
          src={props.plateUrl}
          style={{position: 'absolute', inset: -80, width: 'calc(100% + 160px)', height: 'calc(100% + 160px)', objectFit: 'cover', transform: `translateX(${plateX}px) scale(${plateScale})`, filter: 'saturate(0.9) contrast(1.08)'}}
        />
      ) : <OceanWaves frame={frame} />}
      <div style={{position: 'absolute', inset: 0, background: 'rgba(3,20,38,0.06)'}} />
      <div style={{position: 'absolute', left: characterX, bottom: 12 + bob, width: 830, height: 830, transform: `translateY(${characterY}px) scale(${characterScale})`, transformOrigin: 'center bottom', filter: 'drop-shadow(0 36px 28px rgba(0,0,0,0.42))'}}>
        {props.characterUrl ? <Img src={props.characterUrl} style={{width: '100%', height: '100%', objectFit: 'contain'}} /> : null}
      </div>
      <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
        {[0, 1, 2].map((index) => <path key={index} d={`M-100 ${880 + index * 55} C 260 ${800 + index * 70} 560 ${970 + index * 36} 990 ${875 + index * 45} S 1570 ${780 + index * 65} 2050 ${885 + index * 35}`} fill="none" stroke="#e0f2fe" strokeWidth={8 - index * 2} opacity={0.16 - index * 0.035} strokeDasharray="180 90" strokeDashoffset={frame * (7 + index * 2)} />)}
      </svg>
      {isFall ? <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, pointerEvents: 'none', opacity: splashOpacity}}>
        <ellipse cx="560" cy="900" rx="420" ry="56" fill="none" stroke="#e0f2fe" strokeWidth="14" strokeDasharray="34 24" />
        <ellipse cx="560" cy="900" rx="270" ry="34" fill="none" stroke="#bae6fd" strokeWidth="8" />
      </svg> : null}
    </>
  );
};

const Infographic: React.FC<{props: OceanShotProps; frame: number}> = ({props, frame}) => {
  const {fps} = useVideoConfig();
  const reveal = spring({frame, fps, config: {damping: 17, stiffness: 100}});
  const radius = interpolate(reveal, [0, 1], [0, 270]);
  const pulse = 0.72 + Math.sin(frame / 8) * 0.16;
  return (
    <>
      <div style={{position: 'absolute', inset: 0, background: '#082f49'}} />
      {props.plateUrl ? (
        <Img
          src={props.plateUrl}
          style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', opacity: 0.42, filter: 'saturate(0.75) contrast(1.16)'}}
        />
      ) : null}
      <div style={{position: 'absolute', inset: 0, background: 'rgba(3, 20, 38, 0.38)'}} />
      <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
        <circle cx="670" cy="555" r="310" fill="#0c4a6e" stroke={CYAN} strokeWidth="6" />
        <circle cx="670" cy="555" r={radius} fill="none" stroke={CYAN} strokeWidth="10" opacity={pulse} />
        <circle cx="670" cy="555" r="19" fill={ORANGE} />
        {[0, 1, 2].map((index) => <circle key={index} cx={1160 + index * 190} cy={390 + index * 170} r="14" fill={ORANGE} />)}
        <path d="M670 555 L1160 390 M670 555 L1350 560 M670 555 L1540 730" stroke="#bae6fd" strokeWidth="4" strokeDasharray="13 14" opacity="0.7" />
      </svg>
      <div style={{position: 'absolute', left: 1050, top: 260, right: 120}}>
        <div style={{color: CYAN, fontSize: 28, fontWeight: 800, letterSpacing: 3}}>EXPLAINER DATA</div>
        <div style={{marginTop: 24, fontSize: 58, lineHeight: 1.06, fontWeight: 800}}>{clipText(props.hudGraphic, 112)}</div>
        <div style={{marginTop: 34, color: '#bae6fd', fontSize: 28, lineHeight: 1.38}}>{clipText(props.voiceText, 175)}</div>
      </div>
    </>
  );
};

const StillMotion: React.FC<{props: OceanShotProps; frame: number}> = ({props, frame}) => {
  const {fps} = useVideoConfig();
  const scale = interpolate(frame, [0, fps * props.targetDuration], [1, 1.12], {extrapolateRight: 'clamp'});
  const impact = spring({frame, fps, config: {damping: 14, stiffness: 170}});
  return (
    <>
      <div style={{position: 'absolute', inset: 0, background: '#164e63', transform: `scale(${scale})`}} />
      <div style={{position: 'absolute', left: 120, top: 276, right: 120, transform: `scale(${impact})`, transformOrigin: 'left center'}}>
        <div style={{color: ORANGE, fontSize: 32, fontWeight: 800, letterSpacing: 4}}>IMPACT BEAT</div>
        <div style={{marginTop: 24, fontSize: 82, lineHeight: 0.98, fontWeight: 900}}>{clipText(props.hudGraphic, 82)}</div>
        <div style={{marginTop: 42, maxWidth: 1120, color: '#cffafe', fontSize: 31, lineHeight: 1.35}}>{clipText(props.voiceText, 180)}</div>
      </div>
    </>
  );
};

export const OceanShot: React.FC<OceanShotProps> = (props) => {
  const frame = useCurrentFrame();
  return (
    <Frame shotId={props.shotId} showChrome={props.mode !== '2p5d_broll'}>
      {props.mode === '2p5d_broll' && <Broll props={props} frame={frame} />}
      {props.mode === 'infographic' && <Infographic props={props} frame={frame} />}
      {props.mode === 'still_motion' && <StillMotion props={props} frame={frame} />}
    </Frame>
  );
};
