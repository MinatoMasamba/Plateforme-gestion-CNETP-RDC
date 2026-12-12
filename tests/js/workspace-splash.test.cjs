const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync('templates/static/js/workspace-splash.js', 'utf8');
function launch({reduced = false} = {}) {
  let now = 0, next = 0, removed = false, hidden = false, frames = [];
  const tasks = new Map(), events = {}, properties = {};
  const overlay = {dataset: {}, style: {setProperty: (key, value) => { properties[key] = value; }}, classList: {add: () => { hidden = true; }}, remove: () => { removed = true; }};
  const status = {}, percent = {};
  const document = {documentElement: {dataset: {}}, hidden: false, getElementById: id => ({'workspace-splash-overlay': overlay, 'workspace-splash-status': status, 'workspace-splash-percent': percent})[id], addEventListener: (event, fn) => { events[event] = fn; }};
  vm.runInNewContext(source, {
    document,
    window: {
      matchMedia: () => ({matches: reduced}),
      requestAnimationFrame: fn => frames.push(fn),
      setTimeout: (fn, delay) => { const id = ++next; tasks.set(id, {fn, at: now + delay}); return id; },
    },
  });
  function advance(target) {
    for (;;) {
      const due = [...tasks].filter(([, t]) => t.at <= target).sort((a, b) => a[1].at - b[1].at)[0];
      if (!due) break;
      now = due[1].at; tasks.delete(due[0]); due[1].fn();
    }
    now = target;
  }
  return {
    frame(time) { advance(time); const pending = frames; frames = []; pending.forEach(fn => fn(time)); },
    advance, visibility(value) { document.hidden = value; events.visibilitychange(); },
    hidden: () => hidden, removed: () => removed, progress: () => properties['--workspace-progress'], percent, overlay,
  };
}
for (const reduced of [false, true]) test(`seven seconds and a fully painted bar precede reveal (reduced motion: ${reduced})`, () => {
  const page = launch({reduced}); page.frame(0); page.frame(6999);
  assert.equal(page.hidden(), false); assert.ok(Number(page.progress()) < 1);
  page.frame(7000); assert.equal(page.progress(), '1'); assert.equal(page.percent.textContent, '100 %');
  assert.equal(page.overlay.dataset.state, 'complete'); assert.equal(page.hidden(), false);
  page.frame(7016); page.advance(7265); assert.equal(page.hidden(), false);
  page.advance(7266); assert.equal(page.hidden(), true);
  page.advance(7666); assert.equal(page.removed(), true);
});
test('a hidden tab cannot leave the workspace covered indefinitely', () => {
  const page = launch(); page.frame(0); page.frame(1000); page.visibility(true); page.frame(9000);
    page.advance(10650);
    assert.equal(page.removed(), true);
    assert.equal(page.percent.textContent, '100 %');
});
test('workspace is revealed even when no animation frame is delivered', () => {
    const page = launch();
    page.advance(10650);
    assert.equal(page.removed(), true);
});
test('both application shells use one integrated opening, without a separate iframe', () => {
  for (const file of ['templates/app/app.html', 'templates/ctc/app/app.html']) assert.ok(fs.readFileSync(file, 'utf8').includes('includes/workspace_splash.html'));
  const partial = fs.readFileSync('templates/includes/workspace_splash.html', 'utf8');
  assert.doesNotMatch(partial, /<iframe/);
  assert.match(partial, /workspace-splash-percent/);
});
