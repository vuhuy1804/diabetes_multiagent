import { test, expect } from '@playwright/test';

test('real Flask serialization through React controller renders two actual trace rows', async ({ page }, testInfo) => {
  let actual;
  // Proxy actual HTTP replies; do not construct a frontend response fixture.
  await page.route('**/api/**', async route => {
    const path = new URL(route.request().url()).pathname;
    const response = await route.fetch({ url: `http://127.0.0.1:5001${path}` });
    if (path === '/api/chat') actual = await response.json();
    await route.fulfill({ response });
  });
  await page.goto('/');
  await page.getByRole('textbox', { name: 'Tin nhắn cho GlycoMAS' }).fill('Một người 48 tuổi có nên đi khám tiểu đường không?');
  await page.getByRole('button', { name: 'Gửi tin nhắn', exact: true }).click();
  await expect(page.getByRole('article', { name: 'GlycoMAS', exact: true })).toBeVisible();
  expect(actual.version).toBe('chat-v1');
  expect(actual.payload.agent_trace.map(row => row.agent)).toEqual(['kg_rag', 'explanation']);
  await page.getByText('Hoạt động Agent (2)').click();
  const rows = page.locator('.chat-agent-trace li');
  await expect(rows).toHaveCount(actual.payload.agent_trace.length);
  await expect(rows.nth(0)).toContainText('Truy xuất KG'); await expect(rows.nth(1)).toContainText('Giải thích');
  for (const row of await rows.all()) {
    await expect(row).toContainText('Hoàn tất');
    expect(await row.innerText()).not.toMatch(/^\s*\d*\s*$/);
    expect(await row.locator('.chat-agent-name').evaluate(element => {
      const css = getComputedStyle(element), box = element.getBoundingClientRect();
      return css.visibility === 'visible' && css.opacity !== '0' && box.width > 0 && box.height > 0;
    })).toBe(true);
  }
  await page.screenshot({ path: testInfo.outputPath('flask-trace.png'), fullPage: true });
});
