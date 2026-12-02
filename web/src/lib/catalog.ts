// The catalog as scripts/build_data.py writes it (dist/data.json): resources, trails, decks and the subject sequence.
// The YAML is parsed and validated only in Python; this module only reads the JSON and indexes it for the pages.
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";

export type Resource = {
  id: string;
  name: string;
  type: string;
  group: string;
  area: string;
  verified: boolean;
  url?: string;
  institution?: string;
  professors?: string[];
  topic?: string;
  subject?: string;
  level?: string;
  language?: string;
  translation?: string;
  translation_checked_at?: string;
  note?: string;
  license?: string;
  cost?: string;
  free_certificate?: boolean;
  exam_cost?: string;
  exam_checked_at?: string;
  videos?: number;
  youtube_playlist?: string;
  practice?: string[];
};
export type Step = { resource?: string; pending?: string; module?: string; required?: boolean; comment?: string };
export type Trail = { id: string; order?: number; title: string; description: string; sources?: { name: string; url: string }[]; steps: Step[] };
export type Subject = { name: string; slug: string; area: string; resources: Resource[] };

// npm run build runs from web/; the Python build writes ../dist/data.json. DATA_JSON points elsewhere (Docker).
const file = resolve(process.env.DATA_JSON || "../dist/data.json");
let raw: string;
try {
  raw = readFileSync(file, "utf8");
} catch {
  throw new Error(`${file} not found: run "uv run task build" first, or set DATA_JSON`);
}
const data = JSON.parse(raw) as { resources: Resource[]; trails: Trail[]; next: Record<string, string> };

// The lessons of each playlist, next to data.json only when the build had YouTube API data (build/youtube/):
// {resource_id: [[video_id, title, seconds, embeddable], ...]}. Without the file, the pages have no lesson lists.
export type Lesson = [string, string, number, boolean];
const videosFile = resolve(file, "../videos.json");
const lessonData: Record<string, Lesson[]> = existsSync(videosFile) ? JSON.parse(readFileSync(videosFile, "utf8")) : {};
export const lessonsOf = (r: Resource) => lessonData[r.id] || [];

// Shown on the site, so in Portuguese; same names and order as site/index.html.
export const GROUPS: Record<string, string> = {
  "br-universities": "Universidades BR",
  "independent-courses": "Cursos livres",
  companies: "Empresas e fundações",
  international: "Internacionais",
  "study-repos": "Repositórios de estudo",
  practice: "Prática",
  curricula: "Currículos e roadmaps",
  books: "Livros e plataformas",
  social: "Perfis nas redes",
  certifications: "Certificações",
  documentaries: "Documentários e palestras",
};
export const AREA_ORDER = ["Computação", "Matemática", "Física", "Química", "Biologia", "Saúde", "Engenharia", "Economia", "Administração", "Direito", "Humanidades", "Educação", "Multidisciplinar"];

export const slug = (s: string) =>
  s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
export const safeUrl = (u?: string) => (/^https?:\/\//i.test(u || "") ? u : undefined);
export const inst = (r: Resource) => (r.institution || "").replace(/^GitHub · /, "");
export const who = (r: Resource) => [inst(r), (r.professors || []).join(", ")].filter(Boolean).join(" · ");
export const isPortuguese = (r: Resource) => !r.language || r.language === "português";
export const lang = (r: Resource) => (isPortuguese(r) ? "português" : `${r.language}${r.translation ? ", " + r.translation : ""}`);
export const plural = (n: number, one: string, many: string) => `${n} ${n === 1 ? one : many}`;
// Durations, as clock() and hours() in site/index.html: 1:02:05 or 25:00; 3 h 20 or 45 min.
const pad = (n: number) => String(n).padStart(2, "0");
export function clock(s: number) {
  const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60;
  return h ? `${h}:${pad(m)}:${pad(s % 60)}` : `${m}:${pad(s % 60)}`;
}
export function hours(s: number) {
  const h = Math.floor(s / 3600), m = Math.round(s / 60) % 60;
  return h ? `${h} h${m ? " " + pad(m) : ""}` : `${m} min`;
}

// The badge line under a resource, as tagsFor() in site/index.html.
const MONTHS = ["jan.", "fev.", "mar.", "abr.", "maio", "jun.", "jul.", "ago.", "set.", "out.", "nov.", "dez."];
// prices change: the tag says when the curation saw it (as examCost in site/index.html)
const examCost = (r: Resource) =>
  `exame ${r.exam_cost}${r.exam_checked_at ? ` em ${MONTHS[+r.exam_checked_at.slice(5, 7) - 1]} ${r.exam_checked_at.slice(0, 4)}` : ""}`;
export function tags(r: Resource): { text: string; flag: string } {
  const p: string[] = [];
  if (r.topic || r.area) p.push(r.topic || r.area);
  if (r.videos) p.push(`${r.videos} vídeos`);
  if (r.level && r.level !== "graduação") p.push(r.level);
  if (!isPortuguese(r)) p.push(r.translation && r.translation !== "não confirmada" ? `${r.language}, ${r.translation}` : r.language!);
  if (r.cost && r.cost !== "gratuito") p.push(r.cost);
  if (r.free_certificate) p.push("certificado gratuito");
  if (r.exam_cost) p.push(examCost(r));
  return { text: p.join(" · "), flag: r.verified ? "" : "não verificado" };
}

// The block title and the button that opens the original, as verb() in site/index.html.
export function verb(r: Resource) {
  const u = r.url || "";
  if (/youtube\.com|youtu\.be/.test(u)) return { block: "Assistir", label: "Assistir no YouTube" };
  if (/github\.com|gitlab\.com/.test(u)) return { block: "Estudar", label: "Abrir repositório" };
  if (r.group === "practice") return { block: "Praticar", label: "Abrir plataforma" };
  if (r.group === "books") return { block: "Ler e estudar", label: "Abrir site" };
  if (r.group === "certifications") return { block: "Certificar", label: "Ver certificação" };
  if (r.group === "documentaries") return { block: "Assistir", label: "Assistir" };
  return { block: "Estudar", label: "Abrir site" };
}

// A meta description: the first ~155 characters, cut at a word.
export function describe(text: string, max = 155) {
  const t = text.replace(/\s+/g, " ").trim();
  return t.length <= max ? t : t.slice(0, t.lastIndexOf(" ", max)).replace(/[,;:.\s]+$/, "") + "…";
}

export const resources = data.resources;
export const trails = [...data.trails].sort((a, b) => (a.order ?? 99) - (b.order ?? 99));
export const byId = new Map(resources.map((r) => [r.id, r]));
export const trailsByResource = new Map<string, Trail[]>();
for (const t of trails) for (const e of t.steps) if (e.resource) trailsByResource.set(e.resource, [...(trailsByResource.get(e.resource) || []), t]);

// Subjects: verified first, then Portuguese first, then by name.
const grouped = new Map<string, Resource[]>();
for (const r of resources) if (r.subject) grouped.set(r.subject, [...(grouped.get(r.subject) || []), r]);
const rank = (r: Resource) => (r.verified ? 0 : 2) + (isPortuguese(r) ? 0 : 1);
export const subjects: Subject[] = [...grouped].map(([name, list]) => {
  const areas = new Map<string, number>();
  for (const r of list) areas.set(r.area, (areas.get(r.area) || 0) + 1);
  const area = [...areas].sort((a, b) => b[1] - a[1])[0][0] || "Multidisciplinar";
  const ordered = list.slice().sort((a, b) => rank(a) - rank(b) || a.name.localeCompare(b.name, "pt"));
  return { name, slug: slug(name), area, resources: ordered };
});
subjects.sort((a, b) => a.name.localeCompare(b.name, "pt"));
export const subjectByName = new Map(subjects.map((s) => [s.name, s]));
if (new Set(subjects.map((s) => s.slug)).size !== subjects.length) throw new Error("two subjects have the same slug");
export const nextSubject = (s: string) => subjectByName.get(data.next[s]);

export const trailPath = (t: Trail) => `/trails/${t.id}/`;
export const subjectPath = (s: Subject) => `/subjects/${s.slug}/`;
export const resourcePath = (r: Resource) => `/resources/${r.id}/`;

// Page titles are "<name> · Grade Livre"; a name used by more than one page (a trail and a subject called
// "Python", two courses called "Cálculo II") gets what tells them apart.
const named: [string, string, string][] = [
  ...trails.map((t): [string, string, string] => [trailPath(t), t.title, "Trilha"]),
  ...subjects.map((s): [string, string, string] => [subjectPath(s), s.name, "Disciplina"]),
  ...resources.map((r): [string, string, string] => [resourcePath(r), r.name, inst(r) || GROUPS[r.group] || r.type]),
];
const uses = new Map<string, number>();
for (const [, name] of named) uses.set(name, (uses.get(name) || 0) + 1);
const titles = new Map(named.map(([path, name, extra]) => [path, uses.get(name)! > 1 ? `${name} · ${extra}` : name]));
export const titleOf = (path: string) => titles.get(path)!;

// Every page this project generates, for the sitemap.
export const pages = ["/trails/", "/subjects/", ...named.map(([path]) => path)];
