import {
  nextScenePipelineId,
  nextShotPipelineId,
  stamp,
  suggestCharacterPipelineId,
  suggestLocationPipelineId,
  suggestObjectPipelineId,
  uid,
} from "./ids";
import {
  AppSettings,
  AuthorProfile,
  BibleEntry,
  Character,
  DirectorNotes,
  Location,
  Project,
  ProjectConfig,
  PropObject,
  Scene,
  SceneHeading,
  SceneIntent,
  ScriptElement,
  Shot,
  TimelineEvent,
} from "./types";

export const DEFAULT_SETTINGS: AppSettings = {
  theme: "dark",
  darkPage: false,
  font: "Courier Prime",
  fontSize: 16,
  highContrast: false,
  reducedMotion: false,
  focusMode: false,
};

export const DEFAULT_PROFILE = (): AuthorProfile => ({
  id: uid(),
  name: "Writer",
  email: "",
  defaultCredit: "Written by",
  createdAt: stamp(),
  updatedAt: stamp(),
});

export const DEFAULT_CONFIG = (): ProjectConfig => ({
  paperSize: "A4",
  referenceFrame: "camera",
  strictMode: true,
  defaults: {
    "camera.angle": "eye_level",
    "camera.movement": "static",
    "transition_out": "cut",
  },
  includeDirectorInIndustryFountain: false,
  includeSceneNumbersInExport: false,
  watermark: "",
});

export const blankDirectorNotes = (): DirectorNotes => ({
  tone: "",
  pacing: "",
  direction: "",
  camera: "",
  lighting: "",
  music: "",
  production: "",
  metaphors: "",
});

export const blankSceneIntent = (): SceneIntent => ({
  purpose: "",
  valueShift: "",
  audienceFeeling: "",
  subtext: "",
  motifsInPlay: "",
  mustKeep: "",
});

export const formatSceneHeading = (heading: SceneHeading): string => {
  if (heading.raw && !heading.intExt && !heading.locationText && !heading.timeOfDay) {
    return heading.raw;
  }
  const prefix = heading.intExt ? `${heading.intExt} ` : "";
  const loc = heading.locationText.trim() || "NEW LOCATION";
  const tod = heading.timeOfDay.trim() ? ` - ${heading.timeOfDay.trim().toUpperCase()}` : "";
  return `${prefix}${loc.toUpperCase()}${tod}`;
};

export const parseSceneHeading = (raw: string): SceneHeading => {
  const trimmed = raw.trim();
  const match = trimmed.match(/^(INT\.|EXT\.|I\/E)\s+(.+?)(?:\s+-\s+(.+))?$/i);
  if (!match) {
    return { intExt: "", locationRef: null, locationText: trimmed, timeOfDay: "", raw: trimmed };
  }
  return {
    intExt: match[1].toUpperCase() as "INT." | "EXT." | "I/E",
    locationRef: null,
    locationText: match[2].trim(),
    timeOfDay: (match[3] ?? "").trim(),
    raw: trimmed,
  };
};

export const makeElement = (
  type: ScriptElement["type"],
  text = "",
  author = "Writer"
): ScriptElement => ({
  uid: uid(),
  rev: 1,
  updatedAt: stamp(),
  updatedBy: author,
  type,
  text,
});

export const blankShot = (
  scenes: Scene[],
  locationRef: string | null = null,
  author = "Writer"
): Shot => ({
  uid: uid(),
  rev: 1,
  updatedAt: stamp(),
  updatedBy: author,
  pipelineId: nextShotPipelineId(scenes),
  pipelineIdFrozen: false,
  storyboard: "",
  locationRef,
  camera: {
    size: "",
    angle: "",
    angleNote: "",
    movement: "",
    movementNote: "",
    lensMm: null,
    positionNote: "",
    orientationNote: "",
    framingNote: "",
  },
  namedAnchors: {},
  relations: [],
  blocking: [],
  lighting: "",
  sound: { ambience: "", sfx: "", musicCue: "" },
  compositionNote: "",
  durationMs: null,
  transitionOut: "",
  intentNote: "",
  status: "draft",
});

export const blankScene = (
  scenes: Scene[] = [],
  headingText = "INT. NEW LOCATION - DAY",
  author = "Writer"
): Scene => {
  const heading = parseSceneHeading(headingText);
  return {
    uid: uid(),
    rev: 1,
    updatedAt: stamp(),
    updatedBy: author,
    pipelineId: nextScenePipelineId(scenes),
    pipelineIdFrozen: false,
    numberDisplay: String(scenes.length + 1),
    numberLocked: false,
    heading,
    order: scenes.length + 1,
    synopsis: "",
    status: "draft",
    locked: false,
    tags: [],
    elements: [
      makeElement("scene", formatSceneHeading(heading), author),
      makeElement("action", "Begin writing the action.", author),
    ],
    shots: [],
    directorNotes: blankDirectorNotes(),
    intent: blankSceneIntent(),
    beats: [],
    continuity: [],
  };
};

export const blankCharacter = (
  existing: Character[],
  name = "New Character",
  author = "Writer"
): Character => ({
  uid: uid(),
  rev: 1,
  updatedAt: stamp(),
  updatedBy: author,
  pipelineId: suggestCharacterPipelineId(
    name,
    existing.map((c) => c.pipelineId)
  ),
  pipelineIdFrozen: false,
  name,
  cueNames: [name.toUpperCase()],
  role: "",
  summary: "",
  traits: "",
  goals: "",
  fears: "",
  backstory: "",
  arc: "",
  voice: { style: "", accent: "", quality: "", language: "English", voiceNote: "" },
  appearance: { summary: "", body: "", face: "", hair: "", features: "" },
  attires: [],
  relationships: [],
  motifs: "",
  notes: "",
  archived: false,
});

export const blankLocation = (
  existing: Location[],
  name = "New Location",
  author = "Writer"
): Location => ({
  uid: uid(),
  rev: 1,
  updatedAt: stamp(),
  updatedBy: author,
  pipelineId: suggestLocationPipelineId(
    name,
    existing.map((l) => l.pipelineId)
  ),
  pipelineIdFrozen: false,
  name,
  intExt: "INT.",
  description: "",
  anchors: [],
  lightingCharacter: "",
  ambientSound: "",
  notes: "",
  references: [],
});

export const blankObject = (
  existing: PropObject[],
  name = "New Prop",
  author = "Writer"
): PropObject => ({
  uid: uid(),
  rev: 1,
  updatedAt: stamp(),
  updatedBy: author,
  pipelineId: suggestObjectPipelineId(
    name,
    existing.map((o) => o.pipelineId)
  ),
  pipelineIdFrozen: false,
  name,
  description: "",
  locationRef: null,
  handledBy: [],
  category: "prop",
  significance: "hero",
  stateNotes: "",
});

export const blankBibleEntry = (): BibleEntry => ({
  uid: uid(),
  rev: 1,
  updatedAt: stamp(),
  category: "Plot",
  title: "New story bible entry",
  body: "",
  tags: [],
  sceneRefs: [],
  characterRefs: [],
  locationRefs: [],
  unmatchedLinks: "",
});

export const blankTimelineEvent = (order: number): TimelineEvent => ({
  uid: uid(),
  rev: 1,
  updatedAt: stamp(),
  order,
  label: "New event",
  storyTime: "",
  detail: "",
  sceneRefs: [],
  unmatchedLinks: "",
});

export const createEmptyProject = (title = "Untitled Project", author = "Writer"): Project => {
  const now = stamp();
  const scene = blankScene([], "INT. NEW LOCATION - DAY", author);
  return {
    schemaVersion: 3,
    uid: uid(),
    title,
    author,
    genre: "",
    logline: "",
    titlePage: {
      draft: "First Draft",
      date: now.slice(0, 10),
      contact: "",
      copyright: "",
      notes: "",
    },
    config: DEFAULT_CONFIG(),
    story: "",
    scenes: [scene],
    characters: [],
    locations: [],
    objects: [],
    bible: [],
    timeline: [],
    decisions: [],
    comments: [],
    savedQueries: [],
    snapshots: [],
    opLog: [],
    g1Approval: null,
    createdAt: now,
    updatedAt: now,
  };
};

export const createSampleProject = (author = "Writer"): Project => {
  const now = stamp();
  const locId = uid();
  const arjunId = uid();
  const raviId = uid();
  const watchId = uid();
  const shot1Id = uid();
  const shot2Id = uid();

  const location: Location = {
    uid: locId,
    rev: 1,
    updatedAt: now,
    updatedBy: author,
    pipelineId: "LOC_CLASSROOM",
    pipelineIdFrozen: false,
    name: "Classroom",
    intExt: "INT.",
    description: "Dimly lit evening classroom with wooden desks facing a chalkboard.",
    anchors: [
      { uid: uid(), name: "desk_left", description: "Front-left wooden desk near the window", exclusive: true },
      { uid: uid(), name: "doorway", description: "Main corridor entrance at the back", exclusive: true },
      { uid: uid(), name: "lectern", description: "Instructor lectern in front of the chalkboard", exclusive: true },
    ],
    lightingCharacter: "Cool sodium streetlamp through tall windows; warm overhead tungsten off.",
    ambientSound: "Distant rain on glass, faint fluorescent hum.",
    notes: "",
    references: [],
  };

  const arjun: Character = {
    ...blankCharacter([], "Arjun", author),
    uid: arjunId,
    pipelineId: "CHR_ARJUN",
    cueNames: ["ARJUN"],
    role: "Protagonist / Instructor",
    summary: "A meticulous physics teacher haunted by a missed midnight call.",
    traits: "Controlled, observant, guarded",
    goals: "Reconstruct the exact sequence of last night's signal.",
    fears: "Discovering he caused the delay.",
    appearance: {
      summary: "Late 30s, lean build, rolled-up grey shirt sleeves.",
      body: "Lean",
      face: "Sharp jaw, tired eyes",
      hair: "Short dark hair",
      features: "Broken silver wristwatch on left wrist",
    },
    voice: {
      style: "Measured, clipped sentences",
      accent: "Neutral",
      quality: "Low baritone",
      language: "English",
      voiceNote: "Controlled baritone, restrained anger",
    },
  };

  const ravi: Character = {
    ...blankCharacter([arjun], "Ravi", author),
    uid: raviId,
    pipelineId: "CHR_RAVI",
    cueNames: ["RAVI"],
    role: "Student",
    summary: "Arjun's sharpest student who arrived twenty minutes late.",
    traits: "Restless, earnest",
    goals: "Deliver the notebook before Arjun leaves.",
    fears: "Being shut out of the lab.",
  };

  const watch: PropObject = {
    ...blankObject([], "Broken Watch", author),
    uid: watchId,
    pipelineId: "OBJ_WATCH_01",
    description: "Silver wristwatch with cracked crystal, stopped at 11:42.",
    locationRef: locId,
    handledBy: [arjunId],
    category: "prop",
    significance: "hero",
    stateNotes: "Stopped at 11:42",
  };

  const shot1: Shot = {
    uid: shot1Id,
    rev: 1,
    updatedAt: now,
    updatedBy: author,
    pipelineId: "SHOT_001",
    pipelineIdFrozen: false,
    storyboard: "Wide establishing shot of the empty classroom as rain needles the tall windows.",
    locationRef: locId,
    camera: {
      size: "wide",
      angle: "eye_level",
      angleNote: "",
      movement: "static",
      movementNote: "",
      lensMm: 35,
      positionNote: "Back corner",
      orientationNote: "Facing front windows",
      framingNote: "Desk_left in foreground, doorway in deep background",
    },
    namedAnchors: {
      CHR_ARJUN: "desk_left",
      OBJ_WATCH_01: "desk_left",
    },
    relations: [
      { uid: uid(), subjectRef: "OBJ_WATCH_01", relation: "on", objectRef: "desk_left", frame: "scene" },
    ],
    blocking: [],
    lighting: "Cool blue exterior rim, warm practical desk lamp",
    sound: { ambience: "Rain on glass", sfx: "Watch tick absent", musicCue: "None" },
    compositionNote: "Deep staging from doorway to foreground desk",
    durationMs: 4000,
    transitionOut: "cut",
    intentNote: "Establish isolation before Ravi enters.",
    status: "ready",
  };

  const shot2: Shot = {
    uid: shot2Id,
    rev: 1,
    updatedAt: now,
    updatedBy: author,
    pipelineId: "SHOT_002",
    pipelineIdFrozen: false,
    storyboard: "Medium shot on Arjun at desk_left, slight low angle as he looks up toward the doorway.",
    locationRef: locId,
    camera: {
      size: "medium",
      angle: "low",
      angleNote: "",
      movement: "static",
      movementNote: "",
      lensMm: 50,
      positionNote: "",
      orientationNote: "",
      framingNote: "Arjun rule-of-thirds left",
    },
    namedAnchors: {
      CHR_ARJUN: "desk_left",
      CHR_RAVI: "doorway",
    },
    relations: [
      { uid: uid(), subjectRef: "CHR_ARJUN", relation: "facing", objectRef: "CHR_RAVI", frame: "scene" },
    ],
    blocking: [],
    lighting: "Key from desk lamp",
    sound: { ambience: "Rain", sfx: "Door latch click", musicCue: "" },
    compositionNote: "Low angle underscores Arjun's authority.",
    durationMs: 3500,
    transitionOut: "cut",
    intentNote: "Arjun's authority; the audience should feel Ravi's smallness.",
    status: "ready",
  };

  const scene: Scene = {
    uid: uid(),
    rev: 1,
    updatedAt: now,
    updatedBy: author,
    pipelineId: "SC001",
    pipelineIdFrozen: false,
    numberDisplay: "1",
    numberLocked: false,
    heading: {
      intExt: "INT.",
      locationRef: locId,
      locationText: "Classroom",
      timeOfDay: "NIGHT",
      raw: "INT. CLASSROOM - NIGHT",
    },
    order: 1,
    synopsis: "Arjun confronts Ravi about arriving late with the signal log.",
    status: "draft",
    locked: false,
    tags: ["opening", "confrontation"],
    elements: [
      { ...makeElement("scene", "INT. CLASSROOM - NIGHT", author) },
      { ...makeElement("shot_marker", "SHOT_001", author), shotRef: shot1Id },
      {
        ...makeElement(
          "action",
          "Rain needles the tall windows. A broken silver watch rests beside a closed notebook on the front desk.",
          author
        ),
      },
      { ...makeElement("shot_marker", "SHOT_002", author), shotRef: shot2Id },
      { ...makeElement("character", "ARJUN", author), speakerRef: arjunId },
      { ...makeElement("parenthetical", "(quietly)", author), delivery: "quietly" },
      { ...makeElement("dialogue", "Time never waits for anyone.", author), speakerRef: arjunId },
    ],
    shots: [shot1, shot2],
    directorNotes: {
      ...blankDirectorNotes(),
      tone: "Restrained tension",
      pacing: "Unrushed, deliberate",
      lighting: "Sodium streetlamp + single desk practical",
    },
    intent: {
      ...blankSceneIntent(),
      purpose: "Establish the stakes around time and trust.",
      valueShift: "Silence → confrontation",
      audienceFeeling: "Quiet dread",
    },
    beats: [
      {
        uid: uid(),
        characterRef: arjunId,
        wants: "An honest explanation without showing panic",
        happens: "Ravi arrives soaked and hesitant",
        changes: "Arjun realizes the delay was intentional",
      },
    ],
    continuity: [],
  };

  return {
    schemaVersion: 3,
    uid: uid(),
    title: "The Last Signal",
    author,
    genre: "Drama",
    logline: "A broken watch pulls Arjun toward a night he cannot outrun.",
    titlePage: {
      draft: "Sample Draft",
      date: now.slice(0, 10),
      contact: "",
      copyright: "",
      notes: "",
    },
    config: DEFAULT_CONFIG(),
    story: "A story about memory, time, and the courage to return.",
    scenes: [scene],
    characters: [arjun, ravi],
    locations: [location],
    objects: [watch],
    bible: [],
    timeline: [],
    decisions: [],
    comments: [],
    savedQueries: [],
    snapshots: [],
    opLog: [],
    g1Approval: null,
    createdAt: now,
    updatedAt: now,
  };
};
