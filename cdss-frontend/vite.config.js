import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { VitePWA } from "vite-plugin-pwa";

// The Capacitor-wrapped Android build doesn't need (and shouldn't ship) the
// PWA service worker: it caches its own copy of the JS/CSS bundle inside the
// app's WebView storage, which then silently outlives future `adb install -r`
// rebuilds (stale cached bundle keeps calling the old API URL). The native
// APK already gives Capacitor an "installed app" shell, so the service
// worker's job is redundant there anyway.
const isCapacitorBuild = process.env.VITE_TARGET === "capacitor";

export default defineConfig({
  plugins: [
    react(),
    !isCapacitorBuild && VitePWA({
      registerType: "autoUpdate",
      manifest: {
        name: "ClinIQ — Clinical Decision Support",
        short_name: "ClinIQ",
        description: "AI-assisted symptom checks, appointments, and pharmacy access for Douala.",
        theme_color: "#2563eb",
        background_color: "#f8fafc",
        display: "standalone",
        start_url: "/",
        icons: [{ src: "/icon.svg", sizes: "any", type: "image/svg+xml", purpose: "any maskable" }],
      },
      workbox: {
        // App-shell + static assets cached so the self-check form loads
        // offline.
        globPatterns: ["**/*.{js,css,html,svg}"],
        navigateFallback: "/index.html",
        runtimeCaching: [
          {
            // Self-check submissions specifically get durably queued
            // (IndexedDB-backed) and auto-replayed once back online, via
            // Workbox's Background Sync -- this is the one API mutation
            // worth queueing offline; everything else below still just
            // fails fast over NetworkOnly. Must be registered before the
            // catch-all /api/ rule so it matches first.
            urlPattern: ({ url, request }) =>
              url.pathname === "/api/clinical/records/" && request.method === "POST",
            method: "POST",
            handler: "NetworkOnly",
            options: {
              backgroundSync: {
                name: "self-check-queue",
                options: { maxRetentionTime: 24 * 60 }, // retry for up to 24 hours
              },
            },
          },
          {
            urlPattern: ({ url }) => url.pathname.startsWith("/api/"),
            handler: "NetworkOnly",
          },
        ],
      },
    }),
  ],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
});
