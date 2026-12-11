const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const context = {module:{exports:{}}};
vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../../templates/static/js/components/cnetp-math-symbols.js'),'utf8'),context);
const math = context.module.exports;

test('tous les symboles demandés, avec les deux notations de dérivée', () => {
    assert.equal(math.items.length,46);
    for (const glyph of ['≠','≈','≡','±','√x','ⁿ√x','|x|','!','%','<','>','≤','≥','≪','≫','∑','∏','∫','∬','∮','lim','∞','d/dx','f′','∂','Δ','∇','∈','∉','⊂','∪','∩','∅','∀','∃','⇒','⇔','¬','π','θ','⊥','∥','∠','u⃗','ℕ','ℝ']) {
        assert.ok(math.items.some(item=>item.glyph===glyph),glyph);
    }
    for (const item of math.items) assert.ok(math.build(item.id));
});
test('limites avec variables, point d’approche et expression libres', () => {
    assert.equal(math.build('limit',{variable:'y',target:'∞',side:'',expression:'g(y)'}),'lim (y → ∞) g(y)');
    assert.equal(math.build('limit',{variable:'x',target:'0',side:'+',expression:'sin(x)/x'}),'lim (x → 0⁺) sin(x)/x');
});
test('racines, intégrales et dérivées avec paramètres modifiables', () => {
    assert.equal(math.build('root',{degree:'3',expression:'x+1'}),'³√(x+1)');
    assert.equal(math.build('root',{degree:'n+1',expression:'y'}),'ⁿ⁺¹√(y)');
    assert.equal(math.build('integral',{variable:'t',lower:'0',upper:'1',expression:'t²'}),'∫ [0, 1] t² dt');
    assert.equal(math.build('derivative',{variable:'y',order:'2',expression:'g(y)'}),'(d²/dy²) g(y)');
    assert.equal(math.build('vector',{variable:'v'}),'v⃗');
});
test('recherche française avec ou sans accents, et paramètres incomplets', () => {
    assert.ok(math.filter('derivee').some(item=>item.id==='derivative'));
    assert.ok(math.filter('réels').some(item=>item.id==='reals'));
    assert.equal(math.build('root',{degree:'',expression:'x'}),'');
    assert.throws(()=>math.build('inconnu'));
});

test('bornes collées au symbole, éditables avec des valeurs arbitraires', () => {
    const ops=math.buildOps('integral',{lower:'c + 1',upper:'∞',variable:'x',expression:'sin(x)'});
    assert.equal(ops[0].insert,'∫');
    assert.equal(ops[1].insert,'c + 1');
    assert.equal(ops[1].attributes.script,'sub');
    assert.equal(ops[2].insert,'∞');
    assert.equal(ops[2].attributes.script,'super');
    assert.equal(ops[3].insert,' sin(x) dx');
    const root=math.buildOps('root',{degree:'n+1',expression:'y'});
    assert.equal(root[0].insert,'n+1');
    assert.equal(root[0].attributes.script,'super');
});
