const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const context = { module: { exports: {} } };
vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../../templates/static/js/components/cnetp-rich-text.js'), 'utf8'), context);
const rich = context.module.exports;
const plain = value => JSON.parse(JSON.stringify(value));

test('images privées : texte autour, légende et réglages conservés après réouverture', () => {
    const value = { norme: 7, id: 'a'.repeat(32), alt: 'Coupe [A] <profil>', zoom: 125, x: -15, y: 20 };
    const image = rich.serializeImage(value);
    const source = 'Avant\n' + image + '\nAprès';
    rich.validate(source);
    const delta = rich.toDelta(source);
    assert.equal(delta[2].insert.cnetpImage.alt, value.alt);
    assert.deepEqual(plain(rich.toDelta(rich.fromDelta(delta))), plain(delta));
    assert.equal(rich.toPlain(source), 'Avant\n\n' + value.alt + '\n\nAprès');
});

test('images externes, HTML, réglages excessifs et chemins arbitraires refusés', () => {
    for (const source of [
        '![x](https://example.org/image.png){zoom=100|x=0|y=0}',
        '![x](data:image/png;base64,AA){zoom=100|x=0|y=0}',
        '![x](/api/v1/norms/7/images/' + 'a'.repeat(32) + '/){zoom=201|x=0|y=0}',
        '<img src="https://example.org/image.png">',
    ]) assert.throws(() => rich.validate(source));
});

for (const item of JSON.parse(fs.readFileSync(path.join(__dirname, '../fixtures/rich_text_cases.json'), 'utf8'))) {
    test('compatibilité du contenu existant : ' + item.name, () => {
        if (item.error) { assert.throws(() => rich.validate(item.source, item.content_format)); return; }
        const delta = rich.toDelta(item.source, item.content_format);
        assert.equal(rich.toPlain(item.source, item.content_format), item.plain);
        assert.deepEqual(plain(rich.toDelta(rich.fromDelta(delta))), plain(delta));
    });
}

test('une image insérée dans un titre reste un bloc image valide', () => {
    const image = rich.parseImage('![Coupe](/api/v1/norms/7/images/' + 'a'.repeat(32) + '/){zoom=100|x=0|y=0}');
    const source = rich.fromDelta([{insert: {cnetpImage:image}}, {insert:'\n', attributes:{header:2}}]);
    rich.validate(source);
    assert.equal(source.startsWith('![Coupe]'), true);
});
