import test from 'node:test';
import assert from 'node:assert/strict';
import { courseStatusLabel, gradeLabel, formatDateTime } from '../frontend/src/format.js';

test('zero is a grade, an absent grade has its own label', () => {
  assert.equal(gradeLabel(0, 'د'), '0 (د)');
  assert.equal(gradeLabel(18, 'الف'), '18 (الف)');
  assert.equal(gradeLabel(null), 'نمره‌داده‌نشده');
});

test('published and draft courses have distinct labels', () => {
  assert.equal(courseStatusLabel('PUBLISHED'), 'منتشرشده');
  assert.equal(courseStatusLabel('DRAFT'), 'پیش‌نویس');
});

test('invalid dates are safe to display', () => {
  assert.equal(formatDateTime('not-a-date'), '—');
  assert.equal(formatDateTime('2026-01-02T09:07:00'), '2026-01-02 09:07');
});
