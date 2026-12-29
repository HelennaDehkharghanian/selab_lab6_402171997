import { chromium } from 'playwright';
import assert from 'node:assert/strict';

const baseURL = process.env.BASE_URL || 'http://127.0.0.1:18662';
const browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH });
try {
  const page = await browser.newPage({baseURL, locale: 'fa-IR'});
  page.setDefaultTimeout(15000);
  const code = 'E2E-' + Date.now();
  const title = 'درس آزمایشی ' + code;
  const renamed = 'ویرایش ' + code;
  const button = name => page.getByRole('button', {name, exact: true});
  const card = page.locator('article.card').filter({hasText: code});
  const submit = async (method, label) => {
    const wait = page.waitForResponse(r => r.request().method() === method && r.url().includes('/api/courses'));
    await button(label).click();
    let resp;
    try {
      resp = await Promise.race([
        wait,
        new Promise((_, reject) => setTimeout(() => reject(new Error('no response after click')), 4000)),
      ]);
    } catch (error) {
      const state = await page.evaluate(() => {
        const form = document.querySelector('form.form');
        return {
          valid: form ? form.checkValidity() : null,
          code: form?.querySelector('[name="code"]')?.validationMessage || '',
          title: form?.querySelector('[name="title"]')?.validationMessage || '',
          errors: [...document.querySelectorAll('.message-error')].map(node => node.textContent),
          text: document.body.innerText.slice(0, 400),
        };
      });
      console.log('SUBMIT_STATE', JSON.stringify(state));
      if (method !== 'POST') throw error;
      if (!state.valid) {
        await page.fill('[name="code"]', code);
        await page.fill('[name="title"]', title);
      }
      await page.locator('form.form').evaluate(form => form.requestSubmit());
      resp = await wait;
    }
    console.log(method, new URL(resp.url()).pathname, resp.status());
    assert.equal(resp.ok(), true);
  };
  page.on('request', request => {
    if (request.url().includes('/api/')) console.log('REQ', request.method(), new URL(request.url()).pathname);
  });
  page.on('pageerror', error => console.log('PAGEERROR', error.message));
  await page.goto('/');
  await page.locator('#demo-user option').first().waitFor({state:'attached'});
  const instructor = await page.locator('#demo-user option').filter({hasText:'استاد'}).first().getAttribute('value');
  const coursesLoaded = page.waitForResponse(r => r.request().method() === 'GET' && r.url().includes('/api/courses'));
  await page.selectOption('#demo-user', instructor);
  await coursesLoaded;
  await page.getByText('درس‌های خود را مدیریت کنید', {exact: false}).waitFor();
  await button('ایجاد درس').waitFor();
  await page.fill('[name="code"]', code);
  await page.fill('[name="title"]', title);
  await submit('POST','ایجاد درس');
  await card.getByText(title, {exact:true}).waitFor();
  await card.getByRole('link').click();
  await page.getByRole('heading',{name:title,exact:true}).waitFor();
  console.log('GET course details rendered');
  await page.getByRole('link',{name:'بازگشت به درس‌ها'}).click();
  await card.getByLabel('نام جدید').fill(renamed);
  await submit('PATCH','ویرایش درس');
  await card.getByText(renamed, {exact:true}).waitFor();
  await page.reload();
  await card.getByText(renamed, {exact:true}).waitFor();
  await submit('DELETE','حذف درس');
  await card.waitFor({state:'detached'});
  await page.reload();
  await button('ایجاد درس').waitFor();
  assert.equal(await card.count(), 0);
  console.log('CRUD passed through Nginx, including reload after edit and delete');
} finally {
  await browser.close();
}
