import { defineConfig } from "astro/config";

// Web estática (D11): se construye con los JSON de src/data/semanas que escribe `churnalismo exportar`.
// Se publica en https://alejandroborrego.dev/churnalismo/ (GitHub Pages del repo).
export default defineConfig({
  site: "https://alejandroborrego.dev",
  base: "/churnalismo",
  trailingSlash: "always",
  build: { format: "directory" },
});
