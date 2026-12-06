import {
  blankDirectorNotes,
  blankSceneIntent,
  createEmptyProject,
  DEFAULT_CONFIG,
  DEFAULT_PROFILE,
  makeElement,
  parseSceneHeading,
} from "./defaults";
import { nextScenePipelineId, stamp, suggestCharacterPipelineId, uid } from "./ids";
import {
  AuthorProfile,
  BibleEntry,
  Character,
  MigrationReport,
  MigrationReportItem,
  Project,
  Scene,
  TimelineEvent,
} from "./types";

interface LegacyBlock {
  id?: string;
  type?: string;
  text?: string;
}

interface LegacyScene {
  id?: string;
  title?: string;
  blocks?: LegacyBlock[];
  notes?: Record<string, string>;
}

interface LegacyCharacter {
  id?: string;
  name?: string;
  role?: string;
  traits?: string;
  backstory?: string;
  goals?: string;
  fears?: string;
  arc?: string;
  speech?: string;
  relationships?: string;
  motifs?: string;
  notes?: string;
  archived?: boolean;
}

interface LegacyBible {
  id?: string;
  category?: string;
  title?: string;
  body?: string;
  tags?: string;
  sceneLinks?: string;
}

interface LegacyTimeline {
  id?: string;
  order?: number;
  label?: string;
  storyTime?: string;
  sceneLinks?: string;
  detail?: string;
}

export interface LegacyProject {
  id?: string;
  profileId?: string;
  title?: string;
  author?: string;
  genre?: string;
  logline?: string;
  updatedAt?: string;
  scenes?: LegacyScene[];
  story?: string;
  characters?: LegacyCharacter[];
  bible?: LegacyBible[];
  timeline?: LegacyTimeline[];
}

export interface LegacyStore {
  version?: number;
  profiles?: Array<{ id?: string; name?: string; email?: string; password?: string; createdAt?: string }>;
  projects?: LegacyProject[];
}

function resolveSceneRefs(
  rawLinks: string | undefined,
  scenes: Scene[],
  entityLabel: string,
  items: MigrationReportItem[]
): { sceneRefs: string[]; unmatchedLinks: string } {
  if (!rawLinks || !rawLinks.trim()) return { sceneRefs: [], unmatchedLinks: "" };
  const tokens = rawLinks
    .split(/[,;]+/)
    .map((t) => t.trim())
    .filter(Boolean);
  const sceneRefs: string[] = [];
  const unmatched: string[] = [];

  for (const token of tokens) {
    const num = Number(token);
    if (Number.isInteger(num) && num >= 1 && num <= scenes.length) {
      sceneRefs.push(scenes[num - 1].uid);
    } else {
      const byTitle = scenes.find(
        (s) =>
          s.heading.raw.toLowerCase().includes(token.toLowerCase()) ||
          s.pipelineId.toLowerCase() === token.toLowerCase()
      );
      if (byTitle) {
        sceneRefs.push(byTitle.uid);
      } else {
        unmatched.push(token);
      }
    }
  }

  if (unmatched.length > 0) {
    items.push({
      kind: "unmatched_link",
      entity: entityLabel,
      detail: `Unmatched scene reference(s) preserved verbatim: "${unmatched.join(", ")}"`,
    });
  }

  return { sceneRefs, unmatchedLinks: unmatched.join(", ") };
}

export function migrateLegacyProject(
  legacy: LegacyProject,
  authorFallback = "Writer",
  reportItems: MigrationReportItem[] = []
): Project {
  const base = createEmptyProject(legacy.title || "Untitled Project", legacy.author || authorFallback);
  const author = legacy.author || authorFallback;
  const now = stamp();

  const scenes: Scene[] = [];
  for (const ls of legacy.scenes ?? []) {
    const headingRaw = ls.title || ls.blocks?.[0]?.text || "INT. NEW SCENE - DAY";
    const heading = parseSceneHeading(headingRaw);
    const elements = (ls.blocks ?? []).map((b) =>
      makeElement((b.type as any) || "action", b.text ?? "", author)
    );
    if (elements.length === 0) {
      elements.push(makeElement("scene", headingRaw, author));
    }
    const notes = {
      ...blankDirectorNotes(),
      tone: ls.notes?.tone ?? "",
      pacing: ls.notes?.pacing ?? "",
      direction: ls.notes?.direction ?? "",
      camera: ls.notes?.camera ?? "",
      lighting: ls.notes?.lighting ?? "",
      music: ls.notes?.music ?? "",
      production: ls.notes?.production ?? "",
      metaphors: ls.notes?.metaphors ?? "",
    };
    scenes.push({
      uid: ls.id || uid(),
      rev: 1,
      updatedAt: legacy.updatedAt || now,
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
      elements,
      shots: [],
      directorNotes: notes,
      intent: blankSceneIntent(),
      beats: [],
      continuity: [],
    });
  }

  const characters: Character[] = [];
  for (const lc of legacy.characters ?? []) {
    const name = lc.name || "Unnamed Character";
    const pid = suggestCharacterPipelineId(
      name,
      characters.map((c) => c.pipelineId)
    );

    const speech = lc.speech ?? "";
    const relText = lc.relationships ?? "";
    const motifs = lc.motifs ?? "";
    let notes = lc.notes ?? "";

    // Detect BUG-01 duplication: if notes starts with joined speech/rel/motifs, flag it without silently deleting
    const prefixParts = [speech, relText, motifs].filter(Boolean);
    if (prefixParts.length > 0 && notes && prefixParts.some((p) => notes.includes(p))) {
      reportItems.push({
        kind: "duplicate_suspected",
        entity: `Character "${name}"`,
        detail: `Notes may contain duplicated text from speech/relationships/motifs due to earlier v2 bug. Preserved for review.`,
      });
    }

    if ((lc.goals ?? "").includes("\n") || (lc.fears ?? "").includes("\n")) {
      reportItems.push({
        kind: "split",
        entity: `Character "${name}"`,
        detail: `Goals and fears separated into distinct fields.`,
      });
    }

    characters.push({
      uid: lc.id || uid(),
      rev: 1,
      updatedAt: now,
      updatedBy: author,
      pipelineId: pid,
      pipelineIdFrozen: false,
      name,
      cueNames: [name.toUpperCase()],
      role: lc.role ?? "",
      summary: "",
      traits: lc.traits ?? "",
      goals: lc.goals ?? "",
      fears: lc.fears ?? "",
      backstory: lc.backstory ?? "",
      arc: lc.arc ?? "",
      voice: {
        style: speech,
        accent: "",
        quality: "",
        language: "English",
        voiceNote: "",
      },
      appearance: { summary: "", body: "", face: "", hair: "", features: "" },
      attires: [],
      relationships: relText
        ? [{ uid: uid(), targetCharacterRef: "", nature: "Note", notes: relText, evolutionByScene: "" }]
        : [],
      motifs,
      notes,
      archived: Boolean(lc.archived),
    });
  }

  const bible: BibleEntry[] = (legacy.bible ?? []).map((lb) => {
    const { sceneRefs, unmatchedLinks } = resolveSceneRefs(
      lb.sceneLinks,
      scenes,
      `Bible "${lb.title || "Untitled"}"`,
      reportItems
    );
    return {
      uid: lb.id || uid(),
      rev: 1,
      updatedAt: now,
      category: lb.category || "General",
      title: lb.title || "Untitled",
      body: lb.body ?? "",
      tags: (lb.tags ?? "")
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean),
      sceneRefs,
      characterRefs: [],
      locationRefs: [],
      unmatchedLinks,
    };
  });

  const timeline: TimelineEvent[] = (legacy.timeline ?? []).map((lt, idx) => {
    const { sceneRefs, unmatchedLinks } = resolveSceneRefs(
      lt.sceneLinks,
      scenes,
      `Timeline "${lt.label || "Event"}"`,
      reportItems
    );
    return {
      uid: lt.id || uid(),
      rev: 1,
      updatedAt: now,
      order: lt.order ?? idx + 1,
      label: lt.label || "Event",
      storyTime: lt.storyTime ?? "",
      detail: lt.detail ?? "",
      sceneRefs,
      unmatchedLinks,
    };
  });

  return {
    ...base,
    uid: legacy.id || base.uid,
    title: legacy.title || "Untitled Project",
    author,
    genre: legacy.genre ?? "",
    logline: legacy.logline ?? "",
    config: DEFAULT_CONFIG(),
    story: legacy.story ?? "",
    scenes: scenes.length > 0 ? scenes : base.scenes,
    characters,
    bible,
    timeline,
    updatedAt: legacy.updatedAt || now,
  };
}

export function migrateLegacyStore(raw: unknown): {
  profile: AuthorProfile;
  projects: Project[];
  report: MigrationReport;
} {
  const items: MigrationReportItem[] = [];
  const data = (raw && typeof raw === "object" ? (raw as Record<string, unknown>) : {}) as LegacyStore & {
    store?: LegacyStore;
    project?: LegacyProject;
    format?: string;
  };

  const storeObj = data.store ?? data;
  const sourceVersion = storeObj.version ? `v${storeObj.version}` : data.format || "unknown";

  if (data.project && !Array.isArray(storeObj.projects)) {
    // Single .scriptit v1 archive
    const profile = DEFAULT_PROFILE();
    const project = migrateLegacyProject(data.project, profile.name, items);
    items.push({ kind: "schema_upgraded", entity: project.title, detail: "Upgraded legacy .scriptit archive to v3." });
    return {
      profile,
      projects: [project],
      report: { sourceVersion, migratedAt: stamp(), items },
    };
  }

  const profiles = Array.isArray(storeObj.profiles) ? storeObj.profiles : [];
  const firstProfile = profiles[0];
  const hadPasswords = profiles.some((p) => Boolean(p.password));
  if (hadPasswords) {
    items.push({
      kind: "credential_discarded",
      entity: "Profiles",
      detail: "Legacy plaintext passwords were discarded per ADR-S10.",
    });
  }

  const profile: AuthorProfile = {
    id: firstProfile?.id || uid(),
    name: firstProfile?.name || "Writer",
    email: firstProfile?.email || "",
    defaultCredit: "Written by",
    createdAt: firstProfile?.createdAt || stamp(),
    updatedAt: stamp(),
  };

  const profileMap = new Map<string, string>();
  for (const p of profiles) {
    if (p.id && p.name) profileMap.set(p.id, p.name);
  }

  const legacyProjects = Array.isArray(storeObj.projects) ? storeObj.projects : [];
  const projects = legacyProjects.map((lp) => {
    const authorName = (lp.profileId && profileMap.get(lp.profileId)) || lp.author || profile.name;
    return migrateLegacyProject(lp, authorName, items);
  });

  items.push({
    kind: "schema_upgraded",
    entity: "Workspace",
    detail: `Migrated ${projects.length} project(s) from ${sourceVersion} to ScriptIt v3.`,
  });

  return {
    profile,
    projects,
    report: { sourceVersion, migratedAt: stamp(), items },
  };
}
