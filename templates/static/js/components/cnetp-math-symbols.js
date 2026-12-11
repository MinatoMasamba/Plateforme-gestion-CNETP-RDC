/* Catalogue et modèles mathématiques ; l’insertion reste du texte Unicode éditable. */
(function (root) {
    'use strict';
    function field(key, label, value, follow) { return {key:key, label:label, value:value, follow:follow}; }
    var leftRight = [field('left', 'Expression de gauche', 'a'), field('right', 'Expression de droite', 'b')];
    function relation(id, glyph, name, aliases) { return {id:id, glyph:glyph, name:name, aliases:aliases, fields:leftRight, build:p=>p.left+' '+glyph+' '+p.right}; }
    var groups = [
        {name:'Opérations et notations', items:[
            relation('neq','≠','Différent de','ne neq inégalité'), relation('approx','≈','Approximativement égal à','approx approximation'),
            relation('equiv','≡','Identiquement égal ou congru à','equiv congruence'),
            relation('plusminus','±','Plus ou moins','pm incertitude'),
            {id:'sqrt',glyph:'√x',symbol:'√',name:'Racine carrée',aliases:'sqrt',fields:[field('expression','Expression sous la racine','x')],build:p=>'√('+p.expression+')'},
            {id:'root',glyph:'ⁿ√x',symbol:'ⁿ√',name:'Racine n-ième',aliases:'sqrt indice degré',fields:[field('degree','Indice de la racine','n'),field('expression','Expression sous la racine','x')],build:p=>(p.degree==='2'?'':superscript(p.degree))+'√('+p.expression+')'},
            {id:'abs',glyph:'|x|',name:'Valeur absolue ou module',aliases:'vert abs',fields:[field('expression','Expression','x')],build:p=>'|'+p.expression+'|'},
            {id:'factorial',glyph:'!',name:'Factorielle',aliases:'factorial',fields:[field('expression','Nombre ou expression','5')],build:p=>grouped(p.expression)+'!'},
            {id:'percent',glyph:'%',name:'Pourcentage',aliases:'pour cent',fields:[field('expression','Valeur','x')],build:p=>p.expression+' %'},
        ]},
        {name:'Comparaisons et ordres', items:[
            relation('lt','<','Strictement inférieur à','lt less'), relation('gt','>','Strictement supérieur à','gt greater'),
            relation('le','≤','Inférieur ou égal à','le leq'), relation('ge','≥','Supérieur ou égal à','ge geq'),
            relation('ll','≪','Très inférieur à','ll'), relation('gg','≫','Très supérieur à','gg'),
        ]},
        {name:'Analyse et calcul infinitésimal', items:[
            {id:'sum',glyph:'∑',name:'Somme',aliases:'sum sigma',fields:[field('index','Indice','i'),field('lower','Borne inférieure','1'),field('upper','Borne supérieure','n'),field('expression','Terme à sommer','aᵢ')],build:p=>'∑ ('+p.index+' = '+p.lower+'…'+p.upper+') '+p.expression},
            {id:'product',glyph:'∏',name:'Produit',aliases:'prod pi',fields:[field('index','Indice','i'),field('lower','Borne inférieure','1'),field('upper','Borne supérieure','n'),field('expression','Terme du produit','aᵢ')],build:p=>'∏ ('+p.index+' = '+p.lower+'…'+p.upper+') '+p.expression},
            {id:'integral',glyph:'∫',name:'Intégrale',aliases:'int primitive',fields:[field('variable','Variable','x'),field('lower','Borne inférieure','a'),field('upper','Borne supérieure','b'),field('expression','Expression à intégrer','f(x)','f({variable})')],build:p=>'∫ ['+p.lower+', '+p.upper+'] '+p.expression+' d'+p.variable},
            {id:'double-integral',glyph:'∬',name:'Intégrale double',aliases:'iint',fields:[field('variables','Variables','x, y'),field('domain','Domaine','D'),field('expression','Expression à intégrer','f(x, y)','f({variables})')],build:p=>'∬ ('+p.domain+') '+p.expression+' '+p.variables.split(',').map(v=>'d'+v.trim()).join(' ')},
            {id:'contour',glyph:'∮',name:'Intégrale curviligne sur un contour fermé',aliases:'oint contour',fields:[field('variable','Variable','z'),field('domain','Contour','C'),field('expression','Expression à intégrer','f(z)','f({variable})')],build:p=>'∮ ('+p.domain+') '+p.expression+' d'+p.variable},
            {id:'limit',glyph:'lim',name:'Limite',aliases:'lim infini convergence tend',fields:[field('variable','Variable qui tend vers la limite','x'),field('target','Valeur d’approche','∞'),{key:'side',label:'Sens d’approche',value:'',options:[['','Des deux côtés'],['−','Par valeurs inférieures'],['+','Par valeurs supérieures']]},field('expression','Expression étudiée','f(x)','f({variable})')],build:p=>'lim ('+p.variable+' → '+p.target+(p.side?superscript(p.side):'')+') '+p.expression},
            {id:'infinity',glyph:'∞',name:'Infini',aliases:'infty infini'},
            {id:'derivative',glyph:'d/dx',name:'Dérivée',aliases:'derivee d dx',fields:[field('variable','Variable de dérivation','x'),field('order','Ordre de la dérivée','1'),field('expression','Expression à dériver','f(x)','f({variable})')],build:p=>p.order==='1'?'(d/d'+p.variable+') '+p.expression:'(d'+superscript(p.order)+'/d'+p.variable+superscript(p.order)+') '+p.expression},
            {id:'prime',glyph:'f′',name:'Dérivée, notation prime',aliases:'prime derivee',fields:[field('function','Nom de la fonction','f'),field('variable','Variable','x'),field('order','Ordre de la dérivée','1')],build:p=>p.function+(['1','2','3'].includes(p.order)?'′'.repeat(Number(p.order)):'⁽'+superscript(p.order)+'⁾')+'('+p.variable+')'},
            {id:'partial',glyph:'∂',name:'Dérivée partielle',aliases:'partial d rond',fields:[field('variable','Variable de dérivation','x'),field('order','Ordre','1'),field('expression','Expression à dériver','f(x, y)')],build:p=>'(∂'+(p.order==='1'?'':superscript(p.order))+'/∂'+p.variable+(p.order==='1'?'':superscript(p.order))+') '+p.expression},
            {id:'delta',glyph:'Δ',name:'Variation ou discriminant',aliases:'delta',fields:[field('expression','Grandeur','x')],build:p=>'Δ'+grouped(p.expression)},
            {id:'nabla',glyph:'∇',name:'Gradient ou nabla',aliases:'nabla gradient',fields:[field('expression','Expression','f')],build:p=>'∇'+grouped(p.expression)},
        ]},
        {name:'Ensembles et logique', items:[
            relation('in','∈','Appartient à','in appartenance'), relation('notin','∉','N’appartient pas à','notin'),
            relation('subset','⊂','Sous-ensemble, inclus dans','subset inclusion'), relation('union','∪','Union d’ensembles','cup union'),
            relation('intersection','∩','Intersection d’ensembles','cap intersection'), {id:'empty',glyph:'∅',name:'Ensemble vide',aliases:'emptyset'},
            {id:'forall',glyph:'∀',name:'Pour tout',aliases:'forall universel',fields:[field('variable','Variable','x'),field('domain','Ensemble','ℝ'),field('expression','Propriété','P(x)','P({variable})')],build:p=>'∀ '+p.variable+' ∈ '+p.domain+', '+p.expression},
            {id:'exists',glyph:'∃',name:'Il existe au moins un',aliases:'exists existentiel',fields:[field('variable','Variable','x'),field('domain','Ensemble','ℝ'),field('expression','Propriété','P(x)','P({variable})')],build:p=>'∃ '+p.variable+' ∈ '+p.domain+', '+p.expression},
            relation('implies','⇒','Implique, si… alors…','implies implication'), relation('iff','⇔','Équivaut à, si et seulement si','iff equivalence'),
            {id:'not',glyph:'¬',name:'Négation logique',aliases:'neg non',fields:[field('expression','Propriété','P')],build:p=>'¬'+grouped(p.expression)},
        ]},
        {name:'Géométrie et trigonométrie', items:[
            {id:'pi',glyph:'π',name:'Nombre Pi',aliases:'pi 3,14159'}, {id:'theta',glyph:'θ',name:'Angle, Thêta',aliases:'theta'},
            relation('perpendicular','⊥','Perpendiculaire à','perp'), relation('parallel','∥','Parallèle à','parallel'),
            {id:'angle',glyph:'∠',name:'Angle géométrique',aliases:'angle',fields:[field('first','Premier point','A'),field('vertex','Sommet','B'),field('last','Dernier point','C')],build:p=>'∠'+p.first+p.vertex+p.last},
            {id:'vector',glyph:'u⃗',name:'Vecteur',aliases:'vec vecteur',fields:[field('variable','Nom du vecteur','u')],build:p=>p.variable+'⃗'},
        ]},
        {name:'Ensembles de nombres', items:[
            {id:'naturals',glyph:'ℕ',name:'Nombres entiers naturels',aliases:'mathbb N naturel 0 1 2'},
            {id:'reals',glyph:'ℝ',name:'Nombres réels',aliases:'mathbb R réel'},
        ]},
    ];
    var items=groups.flatMap(group=>group.items.map(item=>Object.assign({group:group.name},item)));
    function normalize(value) { return String(value).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().trim(); }
    function filter(query) { var q=normalize(query); return items.filter(item=>normalize(item.name+' '+item.glyph+' '+item.aliases+' '+item.group).includes(q)); }
    function superscript(value) {
        var map={'0':'⁰','1':'¹','2':'²','3':'³','4':'⁴','5':'⁵','6':'⁶','7':'⁷','8':'⁸','9':'⁹','+':'⁺','−':'⁻','-':'⁻','=':'⁼','(':'⁽',')':'⁾','n':'ⁿ','i':'ⁱ','x':'ˣ','y':'ʸ','a':'ᵃ','b':'ᵇ','k':'ᵏ','m':'ᵐ','p':'ᵖ','r':'ʳ','t':'ᵗ'};
        return [...String(value)].every(c=>map[c])?[...String(value)].map(c=>map[c]).join(''):'('+value+')';
    }
    function grouped(value) { return /^[\p{L}\p{N}′]+$/u.test(value)?value:'('+value+')'; }
    function defaults(item) { return Object.fromEntries((item.fields||[]).map(f=>[f.key,f.value])); }
    function build(id, values) {
        var item=items.find(item=>item.id===id);
        if (!item) throw new Error('Symbole inconnu.');
        var params=Object.assign(defaults(item),values);
        if ((item.fields||[]).some(f=>!f.options && !String(params[f.key]??'').trim())) return '';
        return item.build?item.build(params):item.glyph;
    }
    function buildOps(id, values) {
        var item=items.find(item=>item.id===id);
        var p=Object.assign(defaults(item||{}),values);
        if (!build(id,p)) return [];
        function text(value) {return {insert:String(value)};}
        function script(value,position) {return {insert:String(value),attributes:{script:position}};}
        if(id==='integral')return [text('∫'),script(p.lower,'sub'),script(p.upper,'super'),text(' '+p.expression+' d'+p.variable)];
        if(id==='sum'||id==='product')return [text(item.glyph),script(p.index+'='+p.lower,'sub'),script(p.upper,'super'),text(' '+p.expression)];
        if(id==='double-integral'||id==='contour')return [text(item.glyph),script(p.domain,'sub'),text(' '+p.expression+' '+(p.variables?p.variables.split(',').map(v=>'d'+v.trim()).join(' '):'d'+p.variable))];
        if(id==='limit')return [text('lim'),script(p.variable+' → '+p.target+(p.side?superscript(p.side):''),'sub'),text(' '+p.expression)];
        if(id==='root')return (p.degree==='2'?[]:[script(p.degree,'super')]).concat(text('√('+p.expression+')'));
        if((id==='derivative'||id==='partial')&&p.order!=='1') {
            var d=id==='partial'?'∂':'d';
            return [text('('+d),script(p.order,'super'),text('/'+d+p.variable),script(p.order,'super'),text(') '+p.expression)];
        }
        return [text(build(id,p))];
    }
    function alignScripts(container) {
        container.querySelectorAll('[data-cnetp-aligned]').forEach(function(node){
            node.style.marginLeft='';node.style.marginRight='';node.style.display='';delete node.dataset.cnetpAligned;
        });
        container.querySelectorAll('sub + sup').forEach(function(upper){
            var lower=upper.previousElementSibling;
            lower.style.display='inline-block';upper.style.display='inline-block';
            var lowerWidth=lower.offsetWidth,upperWidth=upper.offsetWidth;
            upper.style.marginLeft=-lowerWidth+'px';
            upper.style.marginRight=Math.max(0,lowerWidth-upperWidth)+'px';
            lower.dataset.cnetpAligned='true';upper.dataset.cnetpAligned='true';
        });
    }
    var api={groups:groups,items:items,filter:filter,build:build,buildOps:buildOps,alignScripts:alignScripts,defaults:defaults};
    if (typeof module!=='undefined' && module.exports) module.exports=api;
    if (typeof window==='undefined') return;
    root.CnetpMathSymbols=api;

    var sequence=0;
    function make(tag, cls, text) { var node=document.createElement(tag); if(cls)node.className=cls; if(text!==undefined)node.textContent=text; return node; }
    api.attach=function(quill, options) {
        options=options||{};
        var selected=items[0], params=defaults(selected), dirty=new Set(), savedRange=null, insertedRange=null, savedDocument=null;
        var id='cnetp-math-title-'+(++sequence);
        var dialog=make('dialog','cnetp-math-dialog');
        dialog.id=id+'-dialog';
        if(options.button)options.button.setAttribute('aria-controls',dialog.id);
        dialog.setAttribute('aria-labelledby',id);
        dialog.setAttribute('aria-modal','true');
        var header=make('header','cnetp-math-header');
        header.append(make('span','cnetp-math-icon','∬'));
        var heading=make('div');var title=make('h2','', 'Caractères mathématiques');title.id=id;
        heading.append(title,make('p','','Choisissez un symbole ou composez un modèle.'));header.append(heading);
        var closeButton=make('button','cnetp-math-close','×');closeButton.type='button';closeButton.setAttribute('aria-label','Fermer les caractères mathématiques');header.append(closeButton);
        var searchBox=make('div','cnetp-math-search');
        var search=make('input');search.type='search';search.placeholder='Rechercher : intégrale, limite, racine…';search.setAttribute('aria-label','Rechercher un symbole');search.autocomplete='off';
        var count=make('span','cnetp-math-count');count.setAttribute('role','status');searchBox.append(search,count);
        var body=make('div','cnetp-math-body'),catalog=make('div','cnetp-math-catalog'),details=make('section','cnetp-math-details');
        catalog.setAttribute('aria-label','Catalogue des symboles');
        var detailTitle=make('h3'),preview=make('div','cnetp-math-preview');preview.setAttribute('aria-live','polite');
        var fields=make('div','cnetp-math-fields'),hint=make('p','cnetp-math-hint','Tous les paramètres et le texte inséré restent modifiables.');
        details.append(detailTitle,preview,fields,hint);body.append(catalog,details);
        var footer=make('footer','cnetp-math-footer');
        var symbolButton=make('button','cnetp-math-symbol-only','Insérer le symbole seul');symbolButton.type='button';
        var insertButton=make('button','cnetp-math-insert','Insérer le modèle');insertButton.type='button';
        footer.append(symbolButton,insertButton);dialog.append(header,searchBox,body,footer);document.body.appendChild(dialog);
        function updatePreview() {
            var ops=buildOps(selected.id,params),expression=make('span','cnetp-math-preview-expression');
            preview.replaceChildren();
            if(!ops.length) {preview.textContent='Complétez les paramètres.';insertButton.disabled=true;return;}
            ops.forEach(function(op){
                var script=op.attributes?.script;
                if(script)expression.append(make(script==='sub'?'sub':'sup','',op.insert));
                else expression.append(document.createTextNode(op.insert));
            });
            preview.append(expression);
            root.requestAnimationFrame(()=>alignScripts(expression));
            insertButton.disabled=false;
        }
        function choose(item) {
            selected=item;params=defaults(item);dirty=new Set();
            detailTitle.textContent=item.name;fields.replaceChildren();
            (item.fields||[]).forEach(function(field) {
                var label=make('label','',field.label),input=make(field.options?'select':'input');
                if(field.options)field.options.forEach(function(option){var node=make('option','',option[1]);node.value=option[0];input.append(node);});
                else { input.type='text';input.maxLength=120;input.autocomplete='off';input.spellcheck=false; }
                input.value=params[field.key];input.dataset.mathParameter=field.key;
                input.addEventListener('input',function(){
                    params[field.key]=input.value;dirty.add(field.key);
                    (selected.fields||[]).forEach(function(dependent){
                        if(dependent.follow&&!dirty.has(dependent.key)) {
                            params[dependent.key]=dependent.follow.replace(/\{([^}]+)\}/g,(_,key)=>params[key]||'');
                            fields.querySelector('[data-math-parameter="'+dependent.key+'"]').value=params[dependent.key];
                        }
                    });updatePreview();
                });label.append(input);fields.append(label);
            });
            var modeled=!!item.fields?.length;
            symbolButton.hidden=!modeled;
            insertButton.textContent=modeled?'Insérer le modèle':'Insérer le symbole';
            catalog.querySelectorAll('[data-math-id]').forEach(function(button){var active=button.dataset.mathId===item.id;button.setAttribute('aria-pressed',String(active));button.tabIndex=active?0:-1;});
            updatePreview();
        }
        function renderCatalog() {
            var matches=filter(search.value);catalog.replaceChildren();
            count.textContent=matches.length+' symbole'+(matches.length===1?'':'s');
            if(!matches.length) { catalog.append(make('p','cnetp-math-empty','Aucun symbole trouvé. Essayez un autre mot.'));insertButton.disabled=true;symbolButton.hidden=true;return; }
            groups.forEach(function(group){
                var subset=matches.filter(item=>item.group===group.name);if(!subset.length)return;
                var section=make('section'),groupTitle=make('h3','cnetp-math-group-title',group.name),grid=make('div','cnetp-math-grid');
                subset.forEach(function(item){
                    var button=make('button','cnetp-math-card');button.type='button';button.dataset.mathId=item.id;
                    button.title=item.name;button.setAttribute('aria-label',item.glyph+' : '+item.name);
                    button.append(make('span','cnetp-math-glyph',item.glyph),make('span','cnetp-math-name',item.name));
                    button.addEventListener('click',()=>choose(item));grid.append(button);
                });section.append(groupTitle,grid);catalog.append(section);
            });
            choose(matches.find(item=>item.id===selected.id)||matches[0]);
        }
        function insert(symbolOnly) {
            if(!quill.isEnabled()) {dialog.close();return;}
            if(options.documentId&&String(options.documentId())!==String(savedDocument)) {dialog.close();return;}
            var ops=symbolOnly?[{insert:selected.symbol||selected.glyph}]:buildOps(selected.id,params);
            if(!ops.length)return;
            var value=ops.map(op=>op.insert).join('');
            var index=Math.min(savedRange.index,quill.getLength()-1),length=Math.min(savedRange.length,quill.getLength()-1-index);
            var format=quill.getFormat(index,length),inline={};
            ['bold','italic','underline','size','color','background','link'].forEach(function(key){if(format[key]!==undefined)inline[key]=format[key];});
            var Delta=root.Quill.import('delta');
            quill.history.cutoff();
            var change=new Delta().retain(index).delete(length);
            ops.forEach(op=>{change=change.insert(op.insert,Object.assign({},inline,op.attributes));});
            quill.updateContents(change,'user');
            quill.history.cutoff();
            insertedRange={index:index+value.length,length:0};dialog.close();
        }
        closeButton.addEventListener('click',()=>dialog.close());
        symbolButton.addEventListener('click',()=>insert(true));insertButton.addEventListener('click',()=>insert(false));
        search.addEventListener('input',renderCatalog);
        catalog.addEventListener('keydown',function(event){
            var keys=['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Home','End'];if(!keys.includes(event.key))return;
            var buttons=Array.from(catalog.querySelectorAll('button')),index=buttons.indexOf(event.target);if(index<0)return;
            event.preventDefault();var columns=root.getComputedStyle(event.target.parentElement).gridTemplateColumns.split(' ').length;
            var next=event.key==='Home'?0:event.key==='End'?buttons.length-1:index+(event.key==='ArrowLeft'?-1:event.key==='ArrowRight'?1:event.key==='ArrowUp'?-columns:columns);
            buttons[Math.max(0,Math.min(next,buttons.length-1))].focus();
        });
        dialog.addEventListener('keydown',function(event){if(event.key==='Escape')event.stopPropagation();});
        dialog.addEventListener('click',function(event){var r=dialog.getBoundingClientRect();if(event.target===dialog&&(event.clientX<r.left||event.clientX>r.right||event.clientY<r.top||event.clientY>r.bottom))dialog.close();});
        dialog.addEventListener('close',function(){
            if(insertedRange&&quill.isEnabled())quill.setSelection(insertedRange.index,0,'silent');
            else if(options.button?.isConnected)options.button.focus({preventScroll:true});
            insertedRange=null;
        });
        return {open:function(range){
            if(!quill.isEnabled())return;
            savedRange={index:range.index,length:range.length};savedDocument=options.documentId?options.documentId():null;
            insertedRange=null;search.value='';renderCatalog();catalog.scrollTop=0;
            dialog.showModal();search.focus();
        },close:function(){if(dialog.open)dialog.close();}};
    };
})(typeof window!=='undefined'?window:globalThis);
