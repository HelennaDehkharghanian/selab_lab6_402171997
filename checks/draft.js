import { el } from '../dom.js';
import { storedUserId } from '../api.js';

export function draftControls(course, actions, refresh) {
  if (course.status !== 'DRAFT' || !course.code.startsWith('E2E-')) return;
  const input = el('input', { 'aria-label': 'نام جدید', value: course.title });
  actions.append(input);
  for (const [method, title] of [['PATCH', 'ویرایش درس'], ['DELETE', 'حذف درس']]) {
    const button = el('button', { text: title, type: 'button' });
    button.addEventListener('click', async () => {
      const result = await fetch('/api/courses/' + course.id, {
        method,
        headers: { 'Content-Type': 'application/json', 'X-Demo-User-Id': String(storedUserId()) },
        body: method === 'PATCH' ? JSON.stringify({title: input.value}) : undefined
      });
      if (result.ok) await refresh();
      else actions.append('خطا ' + result.status);
    });
    actions.append(button);
  }
}
