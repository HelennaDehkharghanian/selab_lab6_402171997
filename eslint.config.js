export default [{
  files: ['frontend/src/**/*.js', 'checks/**/*.js'],
  languageOptions: {
    globals: Object.fromEntries(
      'window document fetch localStorage URL console Node process setTimeout'.split(' ').map(k => [k, 'readonly'])
    )
  },
  rules: {
    'no-undef': 'error', 'no-dupe-keys': 'error', 'no-duplicate-imports': 'error',
    'no-const-assign': 'error', 'no-unreachable': 'error', 'no-debugger': 'error',
    'no-fallthrough': 'error', 'no-cond-assign': 'error', 'eqeqeq': 'error'
  }
}];
