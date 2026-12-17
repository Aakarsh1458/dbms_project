import { defineConfig, loadEnv } from "vite";
export default defineConfig(({ mode }) => {
  const endpoint = loadEnv(mode, process.cwd()).VITE_API_BASE_URL;
  const local = !endpoint || endpoint === "http://localhost:8000/api/v1";
  return {
    server: {
      port: 5286,
      strictPort: true,
      proxy: local
        ? { "/api/": { target: "http://127.0.0.1:8000", changeOrigin: true } }
        : {},
    },
    define:
      local && mode === "development"
        ? { "import.meta.env.VITE_API_BASE_URL": JSON.stringify("/api/v1") }
        : {},
  };
});
