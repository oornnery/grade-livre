// Static pages generated from the catalog, served next to the single-page app (site/index.html).
// The output is merged into the repository's dist/ by app/build.py; FastAPI serves both with a strict CSP,
// so nothing may be inlined: no <script>, no <style>.
import { defineConfig } from "astro/config";

export default defineConfig({
  // the public address, from PUBLIC_URL in .env (the same variable the sign-in callbacks use); the fallback is the
  // development server, so a production build must set it
  site: process.env.PUBLIC_URL || "http://localhost:8000",
  output: "static",
  trailingSlash: "always",
  build: { format: "directory", inlineStylesheets: "never" },
  devToolbar: { enabled: false },
  // one stylesheet for every page: /_astro/site.<hash>.css
  vite: { build: { rollupOptions: { output: { assetFileNames: "_astro/site.[hash][extname]" } } } },
});
