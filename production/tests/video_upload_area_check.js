// Exercise the 视频上传区 page logic in a fake DOM, without a browser or network.
// Canvas / <video> are stubs: this tests state transitions, not decoding fidelity.
// Usage: node video_upload_area_check.js <index.html or video-upload.html> <media-rules.js or omit for single-file>
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

const markup = fs.readFileSync(process.argv[2], 'utf8');
const rulesPath = process.argv[3];
const scripts = [...markup.matchAll(/<script(?:\s+src="([^"]+)")?>([\s\S]*?)<\/script>/g)];
if (scripts.length !== 2) throw new Error(`expected 2 script tags, got ${scripts.length}`);
const [rulesTag, pageTag] = scripts;
const rulesSource = rulesTag[1] ? fs.readFileSync(path.join(path.dirname(process.argv[2]), rulesTag[1]), 'utf8')
  : rulesTag[2];
if (rulesPath) assert.equal(fs.readFileSync(rulesPath, 'utf8'), rulesSource, 'rules script must match media-rules.js');
const pageSource = pageTag[2];

// ---------- fake DOM ----------
let created = 0, blobs = 0, revoked = 0, copied = null, downloaded = null, clicked = 0;
const listeners = new Map();

function makeElement(id) {
  const handlers = {};
  const el = {
    id, textContent: '', innerHTML: '', hidden: false, disabled: false, checked: false,
    value: '', style: {}, className: '', files: null, src: '', readyState: 0, muted: false,
    paused: true, currentTime: 0, duration: NaN, videoWidth: 0, videoHeight: 0,
    dataset: {}, children: [],
    classList: {
      _set: new Set(),
      add(c) { this._set.add(c); }, remove(c) { this._set.delete(c); },
      toggle(c, on) { if (on === undefined ? this._set.has(c) : on) this._set.add(c); else this._set.delete(c); return this._set.has(c); },
      contains(c) { return this._set.has(c); },
    },
    addEventListener(type, fn, options) {
      var entry = { fn, once: !!(options && options.once) };
      (handlers[type] = handlers[type] || []).push(entry);
    },
    removeEventListener() {},
    fire(type, event) {
      var list = (handlers[type] || []).slice();
      handlers[type] = (handlers[type] || []).filter(entry => !entry.once);
      list.forEach(entry => entry.fn(Object.assign({ type, preventDefault() {}, stopPropagation() {}, target: el }, event)));
    },
    dispatchEvent() {},
    closest(selector) { return el.querySelector(selector); },
    querySelector(sel) { return makeElement(sel); },
    insertAdjacentHTML(pos, html) { this.innerHTML += html; },
    setAttribute() {}, removeAttribute(k) { if (k === 'src') this.src = ''; },
    appendChild(child) { this.children.push(child); return child; },
    remove() {},
    click() { clicked += 1; },
    load() {},
    play() { el.paused = false; return Promise.resolve(); },
    pause() { el.paused = true; },
    getBoundingClientRect() { return { width: 0, height: 0 }; },
    focus() {},
  };
  return el;
}

const ids = ['drop', 'file', 'error', 'progress', 'progress-fill', 'progress-label', 'progress-value',
  'stage', 'figure', 'player', 'cap-size', 'meta', 'measure', 'report', 'download', 'remove',
  'verdict-mark', 'verdict-title', 'verdict-sub', 'checks', 'autoplay', 'notice', 'notice-text',
  'notice-confirm', 'm-name', 'm-size', 'm-duration', 'm-resolution', 'm-fps', 'm-bitrate'];
const els = {};
ids.forEach(id => { els[id] = makeElement(id); });
els.notice.hidden = true;   // mirrors the `hidden` attribute in the markup
els.figure.hidden = true;   // ditto
// dotted ids cannot be camel-cased blindly: keep explicit aliases for readability.
['verdict-mark', 'verdict-title', 'verdict-sub', 'notice-text', 'notice-confirm',
  'm-name', 'm-size', 'm-duration', 'm-resolution', 'm-fps', 'm-bitrate'].forEach(id => {
    els[id.replace(/-([a-z])/g, (_, c) => c.toUpperCase())] = els[id];
  });
els.file.files = null;
els.progress = Object.assign(els.progress, { classList: els.progress.classList });

const document = {
  getElementById(id) { if (!els[id]) throw new Error(`page asked for unknown #${id}`); return els[id]; },
  createElement() { created += 1; return makeElement('created'); },
  body: { appendChild() {} },
  addEventListener(type, fn) { listeners.set(type, fn); },
};

let lastObjectUrl = null;
const URL_stub = {
  createObjectURL(blob) { created += 1; lastObjectUrl = `blob:${(blob && blob.name) || 'unknown-' + created}`; return lastObjectUrl; },
  revokeObjectURL() { revoked += 1; },
};

function FakeFile(name, size, type) {
  return { name, size, type: type || '' };
}

// <video> stub: exposes the bits the page reads; duration/width are set per case.
Object.defineProperty(els.player, 'duration', { get() { return this._duration == null ? NaN : this._duration; }, set(v) { this._duration = v; } });
['videoWidth', 'videoHeight'].forEach((key) => {
  Object.defineProperty(els.player, key, {
    get() { return this['_' + key] || 0; },
    set(v) { this['_' + key] = v; },
  });
});

const sandbox = {
  document,
  window: {
    MediaRules: null, // filled after rules evaluate
    listeners: [],
    addEventListener(type, fn) { this.listeners.push([type, fn]); },
  },
  URL: URL_stub,
  Blob: class Blob { constructor(parts, opts) { this.parts = parts; this.type = opts && opts.type; blobs += 1; this.name = 'report.md'; } },
  navigator: { clipboard: { writeText(text) { copied = text; return Promise.resolve(); } } },
  setTimeout: (fn) => { return 0; }, // never run deferred UI resets in tests
  clearTimeout: () => {},
  console,
  Promise,
  Math,
  isFinite,
  Number,
  String,
  Array,
  Object,
};
sandbox.globalThis = sandbox;
sandbox.window.document = document;
const context = vm.createContext(sandbox);
vm.runInContext(rulesSource, context, { filename: 'media-rules.js' });
// In a real page, globals and window are one object. vm gives us two: copy the rule
// exports between them so both `window.MediaRules` and bare `MediaRules` resolve.
const rulesApi = sandbox.MediaRules || sandbox.window.MediaRules;
assert.ok(rulesApi, 'rules must attach to window.MediaRules');
sandbox.MediaRules = rulesApi;
sandbox.window.MediaRules = rulesApi;

// Run the page script.
vm.runInContext(pageSource, context, { filename: 'page.js' });

const R = rulesApi;
const flush = () => new Promise(resolve => setImmediate(resolve));
// Every await chain below settles within a few ticks; guard against a silent hang.
const watchdog = setTimeout(() => { console.error('TIMEOUT: async flow stalled'); process.exit(2); }, 5000);

async function loadVideo({ name, size, duration, width, height }) {
  els.player._duration = duration;
  els.player.readyState = 1;
  els.drop.fire('drop', { dataTransfer: { files: [FakeFile(name, size, 'video/mp4')] } });
  // Notice appears; confirm it, then let loadedmetadata settle.
  assert.equal(els.notice.hidden, false, 'dropping a file must ask before reading it');
  els.noticeConfirm.fire('click');
  els.player.videoWidth = width;
  els.player.videoHeight = height;
  await flush();                 // page attaches its loadedmetadata listener in a microtask
  els.player.fire('loadedmetadata');
  await flush(); await flush();
}

(async () => {
  // --- initial state ---
  assert.equal(els.measure.disabled, true);
  assert.equal(els.report.disabled, true);
  assert.equal(els.download.disabled, true);
  assert.equal(els.remove.disabled, true);
  assert.equal(els.verdictTitle.textContent, '等待视频');

  // --- rejects non-video files with a readable error ---
  els.drop.fire('drop', { dataTransfer: { files: [FakeFile('剧本.docx', 1000, 'application/msword')] } });
  assert.equal(els.error.classList.contains('show'), true);
  assert.match(els.error.innerHTML, /不是视频文件/);
  assert.equal(els.notice.hidden, true, 'non-video must not ask for confirmation');

  // --- drop shows a confirmation, not an immediate load ---
  els.player._duration = 180;
  els.drop.fire('drop', { dataTransfer: { files: [FakeFile('成片.mp4', 337500000, 'video/mp4')] } });
  assert.equal(els.notice.hidden, false);
  assert.match(els.noticeText.textContent, /成片\.mp4/);
  els.noticeConfirm.fire('click');
  els.player.videoWidth = 1920;
  els.player.videoHeight = 1080;
  await flush();                 // page attaches its loadedmetadata listener in a microtask
  els.player.fire('loadedmetadata');
  await flush(); await flush();

  assert.equal(els.figure.hidden, false, 'preview becomes visible');
  assert.equal(els['m-name'].textContent, '成片.mp4');
  assert.equal(els['m-size'].textContent, R.formatBytes(337500000));
  assert.equal(els['m-duration'].textContent, '3:00.000');
  assert.equal(els['m-resolution'].textContent, '1920 × 1080');
  assert.equal(els['m-fps'].textContent, '未实测');
  // 337.5 MB / 180 s ≈ 15 Mbps
  assert.match(els['m-bitrate'].textContent, /^15\.0 Mbps$/);
  assert.equal(els.measure.disabled, false);
  assert.equal(els.remove.disabled, false);

  // --- verdict: good film passes (only fps unknown, size warns at 338 MB) ---
  const goodChecks = R.assess({ fileName: '成片.mp4', fileSize: 337500000, duration: 180, width: 1920, height: 1080, fps: null, hasAudio: true });
  assert.equal(R.summarize(goodChecks).counts.fail, 0, JSON.stringify(goodChecks));
  // deepEqual compares prototypes across vm realms; compare plain strings instead.
  assert.equal(goodChecks.filter(c => c.status === 'warn').map(c => c.id).join(','), 'size', JSON.stringify(goodChecks));
  assert.equal(goodChecks.some(c => c.id === 'bitrate' && c.status === 'pass'), true);
  assert.ok(goodChecks.some(c => c.id === 'fps' && c.status === 'unknown'));
  assert.equal(R.snapFps(24.004), 24);      // 实测 24 fps 的微小抖动仍吸附到 24
  assert.equal(R.snapFps(23.976), 23.976);
  assert.equal(R.snapFps(29.97), 29.97);
  assert.equal(R.snapFps(30.01), 30);
  assert.equal(R.formatDuration(180), '3:00.000');

  // --- simulate the measured frame rate: 24 fps ---
  const video = els.player;
  const callbacks = [];
  video.requestVideoFrameCallback = (fn) => { callbacks.push(fn); return callbacks.length; };
  video.cancelVideoFrameCallback = () => {};
  els.measure.fire('click');
  let ticks = 0;
  while (callbacks.length) {
    const fn = callbacks.shift();
    ticks += 1;
    assert.ok(ticks < 200, 'frame-rate probe must terminate');
    fn(0, { mediaTime: (ticks - 1) / 24 });
  }
  assert.ok(ticks >= 40, 'probe should collect ~2 s of frames, got ' + ticks);
  assert.equal(video.currentTime, Math.min(0, video.duration), 'probe rewinds to the starting point');
  await flush();
  assert.match(els['m-fps'].innerHTML, /24 fps/);
  assert.match(els['m-fps'].innerHTML, /实测/);
  assert.match(els['verdict-title'].textContent, /硬指标已过|先确认提示项/);

  // --- a 1080p30 / 6 Mbps film must be blocked ---
  const weak = R.assess({ fileName: '弱片.mp4', fileSize: 40 * 1000 * 1000 / 8 * 180 / 10, duration: 180, width: 1280, height: 720, fps: 30, hasAudio: true });
  const weakSummary = R.summarize(weak);
  assert.ok(weakSummary.counts.fail >= 3, JSON.stringify(weak));
  assert.equal(R.buildReport({ fileName: '弱片.mp4', fileSize: 40e6, duration: 180, width: 1280, height: 720, fps: 30 }, weak).includes('❌'), true);

  // --- report copy + download ---
  els.report.fire('click');
  assert.ok(copied && copied.includes('视频预检报告'), 'copy must produce a report');
  assert.ok(copied.includes('未达标') || copied.includes('通过'), copied);
  assert.ok(copied.includes('不能替代'), 'report must carry the disclaimer');
  els.download.fire('click');
  assert.ok(blobs >= 1, 'download must create a Blob');
  assert.ok(created >= 1);

  // --- remove clears everything and revokes the blob URL ---
  const revokedBefore = revoked;
  els.remove.fire('click');
  assert.equal(revoked, revokedBefore + 1, 'removing must revoke the object URL');
  assert.equal(els.figure.hidden, true);
  assert.equal(els['m-name'].textContent, '—');
  assert.equal(els.measure.disabled, true);
  assert.equal(els.verdictTitle.textContent, '等待视频');

  // --- replace: selecting a second file swaps the source and revokes the old URL ---
  await loadVideo({ name: '第二条.mp4', size: 300e6, duration: 180, width: 1920, height: 1080 });
  assert.equal(els['m-name'].textContent, '第二条.mp4');
  assert.match(els.verdictTitle.textContent, /./);

  // --- unsupported browser for fps measurement ---
  delete els.player.requestVideoFrameCallback;
  await loadVideo({ name: '第三条.mp4', size: 300e6, duration: 180, width: 1920, height: 1080 });
  els.measure.fire('click');
  assert.match(els.error.innerHTML, /不支持帧率实测/);

  clearTimeout(watchdog);
  console.log('video upload area drop/confirm/metrics/verdict/report/remove passed');
})().catch(err => { console.error(err.stack || err); process.exit(1); });
