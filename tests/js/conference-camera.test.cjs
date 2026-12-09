const {test} = require('node:test');
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const vm = require('node:vm');
const context = {};
vm.runInNewContext(readFileSync('templates/static/js/conference-camera.js', 'utf8'), context);
const {nextCamera, switchPublishedCamera} = context.ConferenceCamera;
const front = {kind: 'videoinput', deviceId: 'front'};
const back = {kind: 'videoinput', deviceId: 'back'};
const devices = [front, {kind: 'audioinput', deviceId: 'mic'}, back];
test('cycles through actual cameras only', () => {
  assert.equal(nextCamera(devices, 'front').deviceId, 'back');
  assert.equal(nextCamera(devices, 'back').deviceId, 'front');
  assert.equal(nextCamera([front], 'front'), null);
  assert.equal(nextCamera(devices, 'unknown'), null);
});
function room(switchDevice) {
  return {localParticipant: {videoTrackPublications: new Map([
    ['screen', {source: 'screen_share', track: {mediaStreamTrack: {getSettings: () => ({deviceId: 'screen'})}}}],
    ['cam', {source: 'camera', track: {mediaStreamTrack: {getSettings: () => ({deviceId: 'front'})}}}],
  ])}, switchActiveDevice: switchDevice};
}
test('switches published camera without touching screen share', async () => {
  let calls = 0;
  const selected = await switchPublishedCamera(room(async (kind, id) => {
    calls++; assert.equal(kind, 'videoinput'); assert.equal(id, 'back'); return true;
  }), devices);
  assert.equal(calls, 1); assert.equal(selected.deviceId, 'back');
});
test('single camera does not call the media SDK', async () => {
  assert.equal(await switchPublishedCamera(room(() => {throw Error('unexpected');}), [front]), null);
});
test('failed switch is reported rather than announced as successful', async () => {
  await assert.rejects(switchPublishedCamera(room(async () => false), devices), /ne peut pas/);
  await assert.rejects(switchPublishedCamera(room(async () => {throw Error('unavailable');}), devices), /unavailable/);
});
