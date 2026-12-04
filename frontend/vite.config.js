import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    // Send /api calls to the FastAPI server, so the browser sees one site (no CORS setup needed).
    proxy: {
      "/api": "http://localhost:8000",
    },
  },
});
