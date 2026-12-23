import { defineConfig } from '@playwright/test';
const runId = process.env.PHASE47_BROWSER_RUN_ID || String(Date.now());
process.env.PHASE47_BROWSER_RUN_ID = runId;
export default defineConfig({
  testDir: './browser-tests', testMatch: '**/phase47.spec.js', workers: 1, retries: 0,
  outputDir: `../outputs/phase47-browser-${runId}`,
  reporter: [['list']],
  use: { baseURL: 'http://127.0.0.1:5177', channel: 'msedge', headless: true },
  webServer: [
    { command: 'npm run dev -- --config vite.phase47.config.js', url: 'http://127.0.0.1:5177', reuseExistingServer: false },
    { command: '"..\\.venv\\Scripts\\python.exe" "..\\backend\\scripts\\phase47_mock_server.py"',
      url: 'http://127.0.0.1:5017/api/chat/policy', reuseExistingServer: false },
  ],
});
