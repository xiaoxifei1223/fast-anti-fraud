import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: {
      '/detect': 'http://127.0.0.1:8081',
      '/sample-txn': 'http://127.0.0.1:8081',
      '/review': 'http://127.0.0.1:8081',
      '/redteam': 'http://127.0.0.1:8081',
      '/feedback': 'http://127.0.0.1:8081',
      '/health': 'http://127.0.0.1:8081',
      '/events': 'http://127.0.0.1:8081',
    },
  },
});
