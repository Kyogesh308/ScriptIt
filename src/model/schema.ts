import {
  CameraAngle,
  CameraMovement,
  CameraSize,
  ElementType,
  SpatialRelationType,
  TransitionOut,
} from "./types";

export interface VocabOption<T extends string = string> {
  value: T;
  label: string;
}

export const CAMERA_SIZES: VocabOption<Exclude<CameraSize, "">>[] = [
  { value: "establishing", label: "Establishing" },
  { value: "wide", label: "Wide" },
  { value: "medium", label: "Medium" },
  { value: "close_up", label: "Close-up" },
  { value: "extreme_close_up", label: "Extreme close-up" },
  { value: "over_the_shoulder", label: "Over the shoulder" },
];

export const CAMERA_ANGLES: VocabOption<Exclude<CameraAngle, "">>[] = [
  { value: "eye_level", label: "Eye level" },
  { value: "high", label: "High angle" },
  { value: "low", label: "Low angle" },
  { value: "top_down", label: "Top down" },
  { value: "other", label: "Other (specify note)" },
];

export const CAMERA_MOVEMENTS: VocabOption<Exclude<CameraMovement, "">>[] = [
  { value: "static", label: "Static" },
  { value: "pan", label: "Pan" },
  { value: "tilt", label: "Tilt" },
  { value: "dolly", label: "Dolly" },
  { value: "tracking", label: "Tracking" },
  { value: "crane", label: "Crane" },
  { value: "orbit", label: "Orbit" },
  { value: "handheld", label: "Handheld" },
  { value: "zoom", label: "Zoom" },
  { value: "other", label: "Other (specify note)" },
];

export const TRANSITIONS_OUT: VocabOption<Exclude<TransitionOut, "">>[] = [
  { value: "cut", label: "Cut" },
  { value: "dissolve", label: "Dissolve" },
  { value: "fade_in", label: "Fade in" },
  { value: "fade_out", label: "Fade out" },
  { value: "wipe", label: "Wipe" },
  { value: "push", label: "Push" },
  { value: "slide", label: "Slide" },
  { value: "zoom", label: "Zoom" },
  { value: "match_cut", label: "Match cut" },
  { value: "other", label: "Other" },
];

export const SPATIAL_RELATIONS: VocabOption<SpatialRelationType>[] = [
  { value: "behind", label: "Behind" },
  { value: "in_front_of", label: "In front of" },
  { value: "left_of", label: "Left of" },
  { value: "right_of", label: "Right of" },
  { value: "between", label: "Between" },
  { value: "facing", label: "Facing" },
  { value: "near", label: "Near" },
  { value: "on", label: "On" },
  { value: "attached_to", label: "Attached to" },
];

export const ELEMENT_LABELS: Record<ElementType, string> = {
  scene: "Scene Heading",
  action: "Action",
  character: "Character",
  dialogue: "Dialogue",
  parenthetical: "Parenthetical",
  transition: "Transition",
  dual_dialogue: "Dual Dialogue",
  centered: "Centered",
  lyrics: "Lyrics",
  page_break: "Page Break",
  section: "Section",
  synopsis: "Synopsis",
  note: "Note [[…]]",
  boneyard: "Boneyard /*…*/",
  shot_marker: "Shot Marker",
};

export type ProvenanceStatus =
  | "entered"
  | "derived"
  | "default"
  | "missing"
  | "approved"
  | "stale";

export interface FieldDefinition {
  id: string;
  label: string;
  help: string;
  example?: string;
  type: "text" | "textarea" | "select" | "number" | "checkbox";
  controlledVocab?: VocabOption[];
  neededBy: string;
  kind: "pipeline" | "informational";
  requiredWhen?: string;
  errorCodes?: string[];
}

export const DIRECTOR_NOTE_FIELDS: FieldDefinition[] = [
  {
    id: "tone",
    label: "Tone",
    help: "Emotional register and atmosphere of the scene.",
    example: "Quiet dread under polite restraint",
    type: "textarea",
    neededBy: "Director's Book (I)",
    kind: "informational",
  },
  {
    id: "pacing",
    label: "Pacing",
    help: "Rhythm, beat timing, and editorial tempo.",
    example: "Measured pauses before Arjun speaks",
    type: "textarea",
    neededBy: "Director's Book (I)",
    kind: "informational",
  },
  {
    id: "direction",
    label: "Performance & Direction",
    help: "Acting, staging, and behavioural cues for the scene.",
    example: "Ravi avoids eye contact until the final line",
    type: "textarea",
    neededBy: "Director's Book (I)",
    kind: "informational",
  },
  {
    id: "camera",
    label: "Scene Camera Notes",
    help: "Overall visual approach; per-shot camera specs live in Shots.",
    example: "Locked-off tripod, subtle tightening across the scene",
    type: "textarea",
    neededBy: "Director's Book / DP (I)",
    kind: "informational",
  },
  {
    id: "lighting",
    label: "Lighting",
    help: "Key light direction, contrast ratio, and mood.",
    example: "Cool sodium streetlight from camera-left, deep shadow falloff",
    type: "textarea",
    neededBy: "S3/S8 Look-dev (I)",
    kind: "informational",
  },
  {
    id: "music",
    label: "Music & Sound",
    help: "Score cues, silence, and sonic motifs for the scene.",
    example: "Low cello drone enters after the watch stops",
    type: "textarea",
    neededBy: "S9 Sound Design (I)",
    kind: "informational",
  },
  {
    id: "metaphors",
    label: "Visual Metaphors",
    help: "Recurring visual motifs or symbolic parallels in this scene.",
    example: "Broken watch hands mirror the stalled conversation",
    type: "textarea",
    neededBy: "Director's Book (I)",
    kind: "informational",
  },
  {
    id: "production",
    label: "Production Notes",
    help: "Stunts, VFX, practical effects, props, or logistical constraints.",
    example: "Rain rig on asphalt; practical wristwatch with stopped second hand",
    type: "textarea",
    neededBy: "Production / AD (I)",
    kind: "informational",
  },
];

export const SCENE_INTENT_FIELDS: FieldDefinition[] = [
  {
    id: "purpose",
    label: "Scene Purpose",
    help: "Why this scene exists in the dramatic structure.",
    example: "Forces Arjun to confront the timeline discrepancy",
    type: "textarea",
    neededBy: "Creative Intent Ledger (I)",
    kind: "informational",
  },
  {
    id: "valueShift",
    label: "Value Shift",
    help: "What changes from the start of the scene to the end.",
    example: "Denial → reluctant admission",
    type: "text",
    neededBy: "Creative Intent Ledger (I)",
    kind: "informational",
  },
  {
    id: "audienceFeeling",
    label: "Intended Audience Feeling",
    help: "What the audience should feel leaving this scene.",
    example: "Uneasy suspicion",
    type: "text",
    neededBy: "Director's Book (I)",
    kind: "informational",
  },
  {
    id: "subtext",
    label: "Subtext",
    help: "What is meant beneath the spoken dialogue.",
    example: "Both know the alibi is fabricated",
    type: "textarea",
    neededBy: "Director's Book (I)",
    kind: "informational",
  },
  {
    id: "motifsInPlay",
    label: "Motifs in Play",
    help: "Thematic symbols or echoes active here.",
    example: "Timepieces, rain, threshold",
    type: "text",
    neededBy: "Director's Book (I)",
    kind: "informational",
  },
  {
    id: "mustKeep",
    label: "Must-Keep Constraints",
    help: "Non-negotiable story or visual elements that must survive edits.",
    example: "Watch face must be readable in close-up",
    type: "textarea",
    neededBy: "Staging Review / QA (I)",
    kind: "informational",
  },
];

export const SHOT_FIELDS: FieldDefinition[] = [
  {
    id: "storyboard",
    label: "Storyboard Description",
    help: "Exact visual description of what is framed and happening in this shot.",
    example: "Medium shot on Arjun at desk_left, slight low angle.",
    type: "textarea",
    neededBy: "S5 Storyboard (P)",
    kind: "pipeline",
    requiredWhen: "Required when shot is marked Ready for pipeline",
    errorCodes: ["E-SHOT-001"],
  },
  {
    id: "camera.size",
    label: "Shot Size",
    help: "Framing scale from the controlled Phase 0 vocabulary.",
    type: "select",
    controlledVocab: CAMERA_SIZES,
    neededBy: "S5 Camera Preset (P)",
    kind: "pipeline",
    requiredWhen: "Required when shot is Ready",
    errorCodes: ["E-CAM-001"],
  },
  {
    id: "camera.angle",
    label: "Camera Angle",
    help: "Vertical angle relative to the subject.",
    type: "select",
    controlledVocab: CAMERA_ANGLES,
    neededBy: "S5 Camera Preset (P)",
    kind: "pipeline",
    requiredWhen: "Required when shot is Ready",
    errorCodes: ["E-CAM-002"],
  },
  {
    id: "camera.movement",
    label: "Camera Movement",
    help: "Primary camera motion during the shot.",
    type: "select",
    controlledVocab: CAMERA_MOVEMENTS,
    neededBy: "S5/S7 Animation (P)",
    kind: "pipeline",
  },
  {
    id: "camera.lensMm",
    label: "Lens (mm)",
    help: "Focal length in millimetres (e.g. 35, 50, 85).",
    example: "50",
    type: "number",
    neededBy: "S5 Camera Preset (P)",
    kind: "pipeline",
  },
  {
    id: "transitionOut",
    label: "Transition Out",
    help: "How this shot transitions to the next shot.",
    type: "select",
    controlledVocab: TRANSITIONS_OUT,
    neededBy: "S9 Edit Timeline (P)",
    kind: "pipeline",
  },
  {
    id: "durationMs",
    label: "Duration (ms)",
    help: "Planned shot duration in integer milliseconds (optional).",
    example: "4000",
    type: "number",
    neededBy: "S9 Edit Timeline (P)",
    kind: "pipeline",
  },
];
