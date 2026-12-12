// /sitemap.xml: the app's home and every generated page, with the site URL from PUBLIC_URL (astro.config.mjs).
import type { APIRoute } from "astro";
import { pages } from "../lib/catalog";

export const GET: APIRoute = ({ site }) => {
  const urls = ["/", ...pages].map((p) => `<url><loc>${new URL(p, site).href}</loc></url>`).join("\n");
  const xml = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls}\n</urlset>\n`;
  return new Response(xml, { headers: { "Content-Type": "application/xml" } });
};
