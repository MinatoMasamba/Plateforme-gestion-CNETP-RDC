const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const context = {};
vm.runInNewContext(fs.readFileSync('templates/static/js/components/cnetp-appearance.js', 'utf8'), context);
const normalize = input => JSON.parse(JSON.stringify(context.CnetpAppearance.normalize(input)));

test('des préférences absentes ou corrompues reviennent aux valeurs lisibles', () => {
    for (const input of [null, '', {size: 0, palette: 'constructor', border: 'red;display:none'}]) {
        assert.deepEqual(normalize(input), {size: 100, palette: 'institutional', border: null});
    }
});
test('conserve la taille de lecture, la palette et une bordure hexadécimale', () => {
    assert.deepEqual(normalize({size: '125', palette: 'forest', border: '#AABBCC'}),
        {size: 125, palette: 'forest', border: '#aabbcc'});
    assert.equal(normalize({size: 200}).size, 200);
    assert.equal(normalize({size: 999999}).size, 100);
});
