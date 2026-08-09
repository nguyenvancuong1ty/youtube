import type {MotionPresetId} from './motion-plan';

export type MotionPresetSpec = {
  family: 'broll' | 'infographic' | 'still_motion';
  description: string;
};

export const MOTION_PRESETS: Record<MotionPresetId, MotionPresetSpec> = {
  subject_fall_impact: {family: 'broll', description: 'Subject descends into frame, impacts, then settles.'},
  subject_float_idle: {family: 'broll', description: 'Subject gently bobs in place with ambient depth drift.'},
  subject_enter_lateral: {family: 'broll', description: 'Subject enters from a selected lateral edge.'},
  subject_reaction_punch: {family: 'broll', description: 'Subject reacts with a fast camera punch and hold.'},
  subject_follow_path: {family: 'broll', description: 'Subject follows a shallow animated path through the scene.'},
  subject_exit_frame: {family: 'broll', description: 'Subject exits toward the selected edge.'},
  subject_zero_g_float: {family: 'broll', description: 'Subject drifts with slow zero-gravity rotation.'},
  reveal_radial_expand: {family: 'infographic', description: 'Radial data boundary reveals from a point.'},
  reveal_scale_pivot: {family: 'infographic', description: 'Camera pivots across a comparative scale.'},
  reveal_bar_compare: {family: 'infographic', description: 'Bars grow into a data comparison.'},
  reveal_thermal_drain: {family: 'infographic', description: 'Heat layer drains from subject to environment.'},
  reveal_medical_alert: {family: 'infographic', description: 'Medical HUD alert escalates to a lock state.'},
  impact_hold: {family: 'still_motion', description: 'Short beat punches in and holds.'},
  impact_flash: {family: 'still_motion', description: 'Short beat flashes and resolves to a hold.'},
  impact_text_reveal: {family: 'still_motion', description: 'Kinetic text reveals one phrase at a time.'},
};
