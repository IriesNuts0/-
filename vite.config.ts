import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';
export default defineConfig({ base: process.env.VITE_SITE_BASE || '/', plugins: [react(), tailwindcss()], server: { host: '0.0.0.0', allowedHosts: ['.e2b.app'] } });
