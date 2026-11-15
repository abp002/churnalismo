import { defineConfig } from "astro/config";

// Web estática (D11): se construye con los JSON de src/data/semanas que escribe `churnalismo exportar`.
export default defineConfig({ trailingSlash: "always", build: { format: "directory" } });
