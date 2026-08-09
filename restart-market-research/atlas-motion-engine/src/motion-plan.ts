export type MotionPresetId =
  | 'subject_fall_impact'
  | 'subject_float_idle'
  | 'subject_enter_lateral'
  | 'subject_reaction_punch'
  | 'subject_follow_path'
  | 'subject_exit_frame'
  | 'subject_zero_g_float'
  | 'reveal_radial_expand'
  | 'reveal_scale_pivot'
  | 'reveal_bar_compare'
  | 'reveal_thermal_drain'
  | 'reveal_medical_alert'
  | 'impact_hold'
  | 'impact_flash'
  | 'impact_text_reveal';

export type MotionBeat = {
  at: number;
  action: string;
  duration?: number;
};

export type MotionPlan = {
  schemaVersion: 1;
  preset: MotionPresetId;
  subject?: string;
  camera?: string;
  layerMotion?: string;
  effects?: string[];
  beats: MotionBeat[];
};

export const DEFAULT_MOTION_PLAN: MotionPlan = {
  schemaVersion: 1,
  preset: 'subject_enter_lateral',
  camera: 'push_in',
  layerMotion: 'parallax_settle',
  effects: [],
  beats: [
    {at: 0, action: 'enter'},
    {at: 0.72, action: 'settle'},
  ],
};
