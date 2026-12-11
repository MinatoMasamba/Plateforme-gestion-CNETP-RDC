const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '../../templates/app/app.html'), 'utf8');
const start = html.indexOf('    async function saveEditorVersion(');
const end = html.indexOf('\n    // ==========================================\n    // PANELS TOGGLES', start);
assert.ok(start >= 0 && end > start);
const source = html.slice(start, end);

function fixture(fetcher) {
    const nodes = {};
    function node(id = '') {
        const value = { id, className: '', textContent: '', value: '', attributes: {}, disabled: false,
            setAttribute(key, val) { this.attributes[key] = val; },
            replaceWith(other) { nodes[this.id] = other; },
        };
        value.classList = {
            toggle(name, on) {
                const classes = new Set(value.className.split(/\s+/).filter(Boolean));
                if (on) classes.add(name); else classes.delete(name);
                value.className = [...classes].join(' ');
            },
        };
        return value;
    }
    for (const id of ['ed-save-btn', 'ed-save-icon', 'ed-save-text', 'ed-edit-comment', 'ed-main-textarea']) nodes[id] = node(id);
    nodes['ed-edit-comment'].value = 'Version de contrôle';
    const state = { document: {id: 7, title: 'Norme'}, text: 'Premier texte', isSaving: false };
    const toasts = [], calls = [];
    const context = {
        editorState: state,
        document: { getElementById: id => nodes[id] || null, createElement: () => node() },
        window: {
            CnetpRichText: {},
            showAppToast: (...args) => toasts.push(args),
            fetchWithTimeout: async (url, options) => {
                calls.push(JSON.parse(options.body));
                return fetcher ? fetcher(url, options) : {ok:true, json: async () => ({id: calls.length, content: calls.at(-1).content, content_format:'md'})};
            },
            lucide: { createIcons() {
                // Comme Lucide : le nouveau SVG rend obsolète la référence précédente.
                const previous = nodes['ed-save-icon'];
                const svg = node(previous.id);
                svg.className = previous.className;
                svg.attributes = {...previous.attributes};
                previous.replaceWith(svg);
            } },
        },
        getCookie: () => 'test-csrf',
        getDocumentFormat: () => 'md',
        validateSaveBtn() {
            nodes['ed-save-btn'].disabled = state.isSaving || !(state.text !== state.document.latest_version?.content || nodes['ed-edit-comment'].value);
        },
        console: {error() {}, warn() {}},
    };
    vm.createContext(context);
    vm.runInContext(source + '\nglobalThis.save = saveEditorVersion;', context);
    return {context, nodes, state, calls, toasts};
}

function assertIdle(nodes, state) {
    assert.equal(state.isSaving, false);
    assert.equal(nodes['ed-save-btn'].attributes['aria-busy'], 'false');
    assert.equal(nodes['ed-save-icon'].attributes['data-lucide'], 'save');
    assert.equal(nodes['ed-save-icon'].className.includes('animate-spin'), false);
    assert.equal(nodes['ed-save-text'].textContent, 'Sauvegarder la version');
}

test('deux sauvegardes successives ; un historique lent ne bloque pas le bouton', {timeout: 1000}, async () => {
    const {context, nodes, state, calls} = fixture();
    context.loadHistoryData = () => new Promise(() => {});
    await context.save();
    assertIdle(nodes, state);
    state.text = 'Deuxième texte';
    nodes['ed-edit-comment'].value = 'Deuxième version';
    context.validateSaveBtn();
    assert.equal(nodes['ed-save-btn'].disabled, false);
    await context.save();
    assert.equal(calls.length, 2);
    assert.equal(state.document.latest_version.content, 'Deuxième texte');
    assertIdle(nodes, state);
});

test('une erreur libère le bouton et conserve le brouillon', async () => {
    const {context, nodes, state, toasts} = fixture(async () => {throw new Error('Connexion interrompue');});
    await context.save();
    assertIdle(nodes, state);
    assert.equal(nodes['ed-save-btn'].disabled, false);
    assert.equal(nodes['ed-edit-comment'].value, 'Version de contrôle');
    assert.equal(state.text, 'Premier texte');
    assert.equal(toasts.at(-1)[1], 'error');
});

test('pas de double envoi ; les modifications pendant la requête restent non sauvegardées', async () => {
    let finish;
    const {context, nodes, state, calls} = fixture(() => new Promise(resolve => {finish = resolve;}));
    const first = context.save();
    assert.equal(state.isSaving, true);
    await context.save();
    assert.equal(calls.length, 1);
    state.text = 'Brouillon saisi pendant la requête';
    nodes['ed-edit-comment'].value = 'Commentaire en cours';
    finish({ok:true, json: async () => ({id:1, content:'Premier texte', content_format:'md'})});
    await first;
    assertIdle(nodes, state);
    assert.equal(state.document.latest_version.content, 'Premier texte');
    assert.equal(state.text, 'Brouillon saisi pendant la requête');
    assert.equal(nodes['ed-edit-comment'].value, 'Commentaire en cours');
    assert.equal(nodes['ed-save-btn'].disabled, false);
});
