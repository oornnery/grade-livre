// Copies the single-page app's look into the static pages, so both stay identical:
// the <style> blocks of site/index.html become src/generated/app.css (bundled by Astro into a linked file)
// and its <link> tags (Google Fonts) become src/generated/links.json. Runs before every build.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";

const site = readFileSync(new URL("../../site/index.html", import.meta.url), "utf8");
const css = [...site.matchAll(/<style>(.*?)<\/style>/gs)].map((m) => m[1]).join("\n");
if (!css.trim()) throw new Error("site/index.html has no <style> block");
const links = [...site.matchAll(/<link ([^>]*)>/g)].map((m) =>
  Object.fromEntries([...m[1].matchAll(/([a-z-]+)="([^"]*)"/g)].map((a) => [a[1], a[2]])),
);

const out = new URL("../src/generated/", import.meta.url);
mkdirSync(out, { recursive: true });
writeFileSync(new URL("app.css", out), css);
writeFileSync(new URL("links.json", out), JSON.stringify(links, null, 2));
console.log(`sync-css: ${css.length} bytes of CSS, ${links.length} links`);
