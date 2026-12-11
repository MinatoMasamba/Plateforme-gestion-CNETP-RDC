const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const context = {};
vm.runInNewContext(fs.readFileSync('templates/static/js/conference-admin.js', 'utf8'), context);
const {matches} = context.CnetpConferenceScope;

test('filtre par SC et GT dans la même affectation', () => {
    const rows = [{sc:'1',wg:'11'}, {sc:'2',wg:'22'}];
    assert.equal(matches(rows, ['1'], []), true);
    assert.equal(matches(rows, ['1','2'], ['22']), true);
    assert.equal(matches(rows, ['1'], ['22']), false);
    assert.equal(matches(rows, [], ['11']), true);
});
test('sans filtre les comptes sans affectation restent sélectionnables', () => {
    assert.equal(matches([], [], []), true);
    assert.equal(matches([], ['1'], []), false);
    assert.equal(matches([{sc:'1',wg:null}], ['1'], []), true);
    assert.equal(matches([{sc:'1',wg:null}], ['1'], ['11']), false);
});
