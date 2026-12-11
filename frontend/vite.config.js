import path from "node:path";
import vue from "@vitejs/plugin-vue";
import frappeui from "frappe-ui/vite";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [
    frappeui({
      frontendRoute: "/field-capture",
      frappeProxy: true,
      jinjaBootData: true,
      buildConfig: {
        outDir: "../agrims/public/frontend",
        indexHtmlPath: "../agrims/www/field-capture.html",
        emptyOutDir: true,
        sourcemap: false,
      },
    }),
    vue(),
  ],
  build: { chunkSizeWarningLimit: 2500 },
  resolve: { alias: { "@": path.resolve(__dirname, "src") } },
  server: { allowedHosts: true },
});
