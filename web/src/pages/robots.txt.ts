// /robots.txt: everything may be crawled; points to the sitemap.
import type { APIRoute } from "astro";

export const GET: APIRoute = ({ site }) => new Response(`User-agent: *\nAllow: /\n\nSitemap: ${new URL("/sitemap.xml", site).href}\n`);
