import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './tests',
  use: {
    baseURL: 'http://127.0.0.1:4173',
    viewport: {width: 1440, height: 960},
    reducedMotion: 'reduce',
    trace: 'retain-on-failure',
  },
  webServer: {
    command: 'uv run --locked python -m tests.server',
    url: 'http://127.0.0.1:4173/project/',
    stderr: 'pipe',
  },
});
