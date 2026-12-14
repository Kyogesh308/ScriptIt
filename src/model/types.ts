export type ThemeMode = "dark" | "light";
export type WorkspaceMode = "Write" | "Direct" | "Review";
export type WorkspaceTab =
  | "Screenplay"
  | "Dashboard"
  | "Story"
  | "Characters"
  | "Locations & Props"
  | "Story Bible"
  | "Timeline"
  | "Continuity"
  | "Search"
  | "Readiness"
  | "Env & Anchors (G3)"
  | "Character (G2)"
  | "Storyboard (G4)"
  | "Look-Dev"
  | "Render Jobs"
  | "Voice (G5)"
  | "Performance (G6)"
  | "Compare (X-02)"
  | "Delivery Mapping"
  | "Blocking & Actions"
  | "Motion Library"
  | "Path Preview"
  | "Scene Review (G7)"
  | "Impact Viewer"
  | "Exports"
  | "Settings";

export type ElementType =
  | "scene"
  | "action"
  | "character"
  | "dialogue"
  | "parenthetical"
  | "transition"
  | "dual_dialogue"
  | "centered"
  | "lyrics"
  | "page_break"
  | "section"
  | "synopsis"
  | "note"
  | "boneyard"
  | "shot_marker";

export type CameraSize =
  | ""
  | "establishing"
  | "wide"
  | "medium"
  | "close_up"
  | "extreme_close_up"
  | "over_the_shoulder";

export type CameraAngle =
  | ""
  | "eye_level"
  | "high"
  | "low"
  | "top_down"
  | "other";

export type CameraMovement =
  | ""
  | "static"
  | "pan"
  | "tilt"
  | "dolly"
  | "tracking"
  | "crane"
  | "orbit"
  | "handheld"
  | "zoom"
  | "other";

export type TransitionOut =
  | ""
  | "cut"
  | "dissolve"
  | "fade_in"
  | "fade_out"
  | "wipe"
  | "push"
  | "slide"
  | "zoom"
  | "match_cut"
  | "other";

export type SpatialRelationType =
  | "behind"
  | "in_front_of"
  | "left_of"
  | "right_of"
  | "between"
  | "facing"
  | "near"
  | "on"
  | "attached_to";

export interface AuthorProfile {
  id: string;
  name: string;
  email: string;
  defaultCredit: string;
  createdAt: string;
  updatedAt: string;
}

export interface AppSettings {
  theme: ThemeMode;
  darkPage: boolean;
  font: string;
  fontSize: number;
  highContrast: boolean;
  reducedMotion: boolean;
  focusMode: boolean;
}

export interface TitlePage {
  draft: string;
  date: string;
  contact: string;
  copyright: string;
  notes: string;
}

export interface ProjectConfig {
  paperSize: "A4" | "Letter";
  referenceFrame: "camera" | "scene";
  strictMode: boolean;
  defaults: Record<string, string>;
  includeDirectorInIndustryFountain: boolean;
  includeSceneNumbersInExport: boolean;
  watermark: string;
}

export interface ScriptElement {
  uid: string;
  rev: number;
  updatedAt: string;
  updatedBy: string;
  type: ElementType;
  text: string;
  speakerRef?: string;
  extension?: string;
  delivery?: string;
  dualGroupId?: string;
  shotRef?: string;
  sceneNumber?: string;
}

export interface SceneHeading {
  intExt: "INT." | "EXT." | "I/E" | "";
  locationRef: string | null;
  locationText: string;
  timeOfDay: string;
  raw: string;
}

export interface DirectorNotes {
  tone: string;
  pacing: string;
  direction: string;
  camera: string;
  lighting: string;
  music: string;
  production: string;
  metaphors: string;
}

export interface SceneIntent {
  purpose: string;
  valueShift: string;
  audienceFeeling: string;
  subtext: string;
  motifsInPlay: string;
  mustKeep: string;
}

export interface CharacterBeat {
  uid: string;
  characterRef: string;
  wants: string;
  happens: string;
  changes: string;
}

export type ContinuityKind = "attire" | "injury" | "prop" | "time" | "weather" | "set";

export interface ContinuityState {
  uid: string;
  entityRef: string;
  entityKind: "character" | "object" | "location";
  sceneRef: string;
  kind: ContinuityKind;
  state: string;
  causeNote: string;
}

export interface SpatialRelation {
  uid: string;
  subjectRef: string;
  relation: SpatialRelationType;
  objectRef: string;
  frame: string; // "camera" | "scene" | "character:<ID>"
}

export interface BlockingStep {
  uid: string;
  entityRef: string;
  fromAnchor: string;
  toAnchor: string;
  action: string;
  timingNote: string;
}

export interface ShotCamera {
  size: CameraSize;
  angle: CameraAngle;
  angleNote: string;
  movement: CameraMovement;
  movementNote: string;
  lensMm: number | null;
  positionNote: string;
  orientationNote: string;
  framingNote: string;
}

export interface ShotSound {
  ambience: string;
  sfx: string;
  musicCue: string;
}

export interface Shot {
  uid: string;
  rev: number;
  updatedAt: string;
  updatedBy: string;
  pipelineId: string;
  pipelineIdFrozen: boolean;
  storyboard: string;
  locationRef: string | null;
  camera: ShotCamera;
  namedAnchors: Record<string, string>; // entityPipelineId -> anchorName
  relations: SpatialRelation[];
  blocking: BlockingStep[];
  lighting: string;
  sound: ShotSound;
  compositionNote: string;
  durationMs: number | null;
  transitionOut: TransitionOut;
  intentNote: string;
  status: "draft" | "ready" | "locked";
}

export interface Scene {
  uid: string;
  rev: number;
  updatedAt: string;
  updatedBy: string;
  pipelineId: string;
  pipelineIdFrozen: boolean;
  numberDisplay: string;
  numberLocked: boolean;
  heading: SceneHeading;
  order: number;
  synopsis: string;
  status: "draft" | "ready" | "locked";
  locked: boolean;
  tags: string[];
  elements: ScriptElement[];
  shots: Shot[];
  directorNotes: DirectorNotes;
  intent: SceneIntent;
  beats: CharacterBeat[];
  continuity: ContinuityState[];
}

export interface Attire {
  uid: string;
  pipelineId: string;
  pipelineIdFrozen: boolean;
  name: string;
  description: string;
  sceneRefs: string[];
  isDefault: boolean;
}

export interface CharacterRelationship {
  uid: string;
  targetCharacterRef: string;
  nature: string;
  notes: string;
  evolutionByScene: string;
}

export interface Character {
  uid: string;
  rev: number;
  updatedAt: string;
  updatedBy: string;
  pipelineId: string;
  pipelineIdFrozen: boolean;
  name: string;
  cueNames: string[];
  role: string;
  summary: string;
  traits: string;
  goals: string;
  fears: string;
  backstory: string;
  arc: string;
  voice: {
    style: string;
    accent: string;
    quality: string;
    language: string;
    voiceNote: string;
  };
  appearance: {
    summary: string;
    body: string;
    face: string;
    hair: string;
    features: string;
  };
  attires: Attire[];
  relationships: CharacterRelationship[];
  motifs: string;
  notes: string;
  archived: boolean;
}

export interface Anchor {
  uid: string;
  name: string; // [a-z][a-z0-9_]*
  description: string;
  exclusive: boolean;
}

export interface Location {
  uid: string;
  rev: number;
  updatedAt: string;
  updatedBy: string;
  pipelineId: string;
  pipelineIdFrozen: boolean;
  name: string;
  intExt: "INT." | "EXT." | "I/E";
  description: string;
  anchors: Anchor[];
  lightingCharacter: string;
  ambientSound: string;
  notes: string;
  references: string[];
}

export interface PropObject {
  uid: string;
  rev: number;
  updatedAt: string;
  updatedBy: string;
  pipelineId: string;
  pipelineIdFrozen: boolean;
  name: string;
  description: string;
  locationRef: string | null;
  handledBy: string[];
  category: "prop" | "furniture" | "set_dressing";
  significance: "hero" | "background";
  stateNotes: string;
}

export interface BibleEntry {
  uid: string;
  rev: number;
  updatedAt: string;
  category: string;
  title: string;
  body: string;
  tags: string[];
  sceneRefs: string[];
  characterRefs: string[];
  locationRefs: string[];
  unmatchedLinks: string;
}

export interface TimelineEvent {
  uid: string;
  rev: number;
  updatedAt: string;
  order: number;
  label: string;
  storyTime: string;
  detail: string;
  sceneRefs: string[];
  unmatchedLinks: string;
}

export interface Decision {
  uid: string;
  targetRef: string;
  what: string;
  why: string;
  at: string;
  by: string;
}

export interface CommentAnnotation {
  uid: string;
  targetRef: string;
  field: string;
  author: string;
  text: string;
  createdAt: string;
  resolved: boolean;
}

export interface SavedQuery {
  uid: string;
  name: string;
  query: string;
}

export interface Snapshot {
  uid: string;
  name: string;
  note: string;
  createdAt: string;
  projectJson: string;
}

export interface OperationLogEntry {
  uid: string;
  at: string;
  by: string;
  op: string;
  targetUid: string;
  summary: string;
}

export interface G1Approval {
  approvedAt: string;
  approvedBy: string;
  stagingIrHash: string;
  sourceHash: string;
  stale: boolean;
}

export interface Project {
  schemaVersion: 3;
  uid: string;
  title: string;
  author: string;
  genre: string;
  logline: string;
  titlePage: TitlePage;
  config: ProjectConfig;
  story: string;
  scenes: Scene[];
  characters: Character[];
  locations: Location[];
  objects: PropObject[];
  bible: BibleEntry[];
  timeline: TimelineEvent[];
  decisions: Decision[];
  comments: CommentAnnotation[];
  savedQueries: SavedQuery[];
  snapshots: Snapshot[];
  opLog: OperationLogEntry[];
  g1Approval: G1Approval | null;
  phase1?: {
    anchorBindings?: Record<
      string,
      { xUm: number; yUm: number; zUm: number; yawUdeg: number; clearanceUm: number }
    >;
    lookdevPreset?: string;
    renderEngine?: "WORKBENCH" | "EEVEE" | "CYCLES";
    g2ApprovedAt?: string;
    g3ApprovedAt?: string;
    g4ApprovedAt?: string;
    visualContractApprovedAt?: string;
  };
  createdAt: string;
  updatedAt: string;
}

export interface MigrationReportItem {
  kind: "split" | "duplicate_suspected" | "unmatched_link" | "credential_discarded" | "schema_upgraded";
  entity: string;
  detail: string;
}

export interface MigrationReport {
  sourceVersion: string;
  migratedAt: string;
  items: MigrationReportItem[];
}
