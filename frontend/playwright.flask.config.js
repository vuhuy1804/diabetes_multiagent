import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir: './browser-tests', testMatch: '**/flask-chat.spec.js', workers: 1, retries: 0,
  outputDir: `../outputs/phase46-flask-browser-${Date.now()}`,
  use: { baseURL: 'http://127.0.0.1:5173', channel: 'msedge', headless: true },
  webServer: [
    { command: 'npm run dev', url: 'http://127.0.0.1:5173', reuseExistingServer: false },
    { command: '"..\\.venv\\Scripts\\python.exe" "..\\backend\\scripts\\chat_quality_eval.py" --serve-mock --port 5001', url: 'http://127.0.0.1:5001/api/health', reuseExistingServer: false },
  ],
});
