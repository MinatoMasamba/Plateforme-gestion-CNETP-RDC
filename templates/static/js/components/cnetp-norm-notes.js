(function (root) {
    'use strict';
    let doc = null, sequence = 0, capabilities = {}, draft = null, drafts = [];
    const byId = id => document.getElementById(id);
    const make = (tag, text) => { const n = document.createElement(tag); if (text !== undefined) n.textContent = text; return n; };
    const resolutions = {PENDING:'À examiner',RETAINED:'Retenue',PARTIAL:'Partiellement retenue',NOT_RETAINED:'Non retenue',DISCUSSION:'À discuter en réunion'};
    const kinds = {OBSERVATION:'Observation',RECOMMENDATION:'Recommandation',RAS:'RAS'};
    const statuses = {DRAFT:'À relire',REVIEWED:'Relu',DISMISSED:'Écarté'};
    function updateDrafts(value) {
        if(value) drafts=[value,...drafts.filter(row=>row.id!==value.id)];
        const select=byId('norm-inea-existing');select.replaceChildren(make('option','Choisir un brouillon…'));select.firstChild.value='';
        for(const row of drafts){const option=make('option',(row.purpose==='REPORT'?'Rapport':'Synthèse')+' #'+row.id+' · '+(statuses[row.status] || row.status));option.value=row.id;select.append(option);}
        if(value)select.value=value.id;
    }
    async function request(path, data) {
        const response = await root.fetchWithTimeout(path, data ? {method:'POST',headers:{'Content-Type':'application/json','X-CSRFToken':root.getCookie('csrftoken')},body:JSON.stringify(data)} : {});
        const result = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(result.detail || Object.values(result).flat().join(' ') || 'Opération impossible.');
        return result;
    }
    function url(suffix) { return '/api/v1/norms/' + doc.id + '/' + suffix; }
    function message(text) { byId('norm-notes-summary').textContent = text; }
    function showDraft(value) {
        draft=value;byId('norm-inea-text').value=value.content;byId('norm-inea-comment').value=value.review_comment || '';
        byId('norm-inea-text').readOnly=value.status!=='DRAFT';
        byId('norm-inea-sources').textContent=(value.generated_with_ai?'Proposition IA à vérifier':'Trame documentaire sans modèle IA')+' · '+value.sources.notes.length+' note(s) référencée(s) · '+(statuses[value.status] || value.status);
        byId('norm-notes').querySelectorAll('[data-inea-review]').forEach(button=>{button.disabled=value.status!=='DRAFT';});
        byId('norm-inea-draft').hidden=false;
    }
    function syncRights() {
        const editable = capabilities.can_write === true;
        const editor = byId('ed-main-textarea')?.__cnetpEditor;
        editor?.setReadOnly(!editable || root.matchMedia('(max-width: 699px)').matches);
        if (byId('ed-main-textarea')) byId('ed-main-textarea').readOnly = !editable;
        if (byId('ed-save-btn') && !editable) byId('ed-save-btn').disabled = true;
        byId('norm-editor-rights').textContent = editable ? 'Secrétaire du GT : rédaction et consolidation autorisées.' : 'Lecture de la norme. La rédaction est réservée au secrétaire du GT ; contribuez par une note technique.';
        byId('norm-note-form').hidden = !capabilities.can_submit_note;
        byId('norm-inea-panel').hidden = !capabilities.can_use_inea || !(capabilities.can_prepare_report || capabilities.can_follow_up || editable);
        byId('norm-inea-purpose').querySelector('[value="CONSOLIDATION"]').disabled = !editable;
        if (!editable) byId('norm-inea-purpose').value = 'REPORT';
    }
    function render(notes) {
        const box = byId('norm-notes-list'); box.replaceChildren();
        if (!notes.length) { box.append(make('p','Aucune note déposée pour ce dossier. Vous pouvez soumettre une observation, une recommandation ou RAS.')); return; }
        for (const note of notes) {
            const card = make('article');
            const head = make('div'); head.className = 'norm-note-head';
            head.append(make('strong',kinds[note.kind] || note.kind),make('span',resolutions[note.resolution]));
            card.append(head,make('small', note.author_name + ' · ' + new Date(note.submitted_at).toLocaleString('fr-FR') + ' · ' + (note.version ? 'Version ' + (note.source_snapshot?.version_number || '#' + note.version) : 'Document initial')));
            if (note.clause_reference) card.append(make('h5',note.clause_reference));
            card.append(make('p',note.content));
            if(capabilities.can_write){const sourceLabel=make('label','Référencer dans la prochaine version consolidée');sourceLabel.className='norm-inea-optin';const source=make('input');source.type='checkbox';source.dataset.consolidationNote=note.id;sourceLabel.prepend(source);card.append(sourceLabel);}
            if (note.response) { const response = make('p','Réponse du secrétaire : ' + note.response); response.className='norm-note-response'; card.append(response); }
            if (capabilities.can_review_notes) {
                const form = make('form'); form.className='norm-note-review';
                const label = make('label','Traitement de cet avis'), select = make('select');
                for (const [value,text] of Object.entries(resolutions)) { const option=make('option',text);option.value=value;select.append(option); }
                select.value=note.resolution;label.append(select);
                const explanation=make('textarea');explanation.required=true;explanation.maxLength=10000;explanation.rows=2;explanation.placeholder='Réponse et justification du traitement';explanation.value=note.response;
                const responseLabel=make('label','Réponse motivée');responseLabel.append(explanation);
                const button=make('button','Enregistrer la réponse');button.type='submit';
                form.append(label,responseLabel,button);form.addEventListener('submit', async event => {
                    event.preventDefault(); const key=doc?.id;button.disabled=true;
                    try { await request(url('technical-notes/'+note.id+'/review/'),{revision:note.revision,resolution:select.value,response:explanation.value});if(doc?.id===key)await load(doc); }
                    catch(error){message(error.message);}finally{button.disabled=false;}
                });card.append(form);
            }
            box.append(card);
        }
    }
    async function load(value) {
        const turn=++sequence;doc=value;draft=null;capabilities=value.editorial_capabilities || {};syncRights();
        byId('norm-inea-draft').hidden=true;byId('norm-notes-list').replaceChildren();message('Chargement des avis…');
        try {
            const data=await request(url('technical-notes/'));
            if(turn!==sequence)return;
            capabilities=data.capabilities;syncRights();render(data.results);
            const status=await request(url('editorial-status/'));
            if(turn!==sequence)return;
            message((status.secretary_assigned?'':'Secrétaire du GT non désigné. ') + `${status.received || 0} contributeur(s) sur ${status.expected || 0} · ${status.pending || 0} avis à examiner · ${status.ras || 0} RAS sur la version courante.`);
            if(!byId('norm-inea-panel').hidden){
                const saved=await request(url('assistance-drafts/'));if(turn!==sequence)return;drafts=saved;
                updateDrafts();
            }
        } catch(error) { if(turn===sequence)message(error.message); }
    }
    function init() {
        if(!byId('norm-notes'))return;
        root.addEventListener('norme:loaded',event=>load(event.detail));
        root.addEventListener('resize',syncRights);
        byId('norm-notes').querySelector('[data-notes-refresh]').addEventListener('click',()=>{if(doc)load(doc);});
        byId('norm-inea-existing').addEventListener('change',event=>{const row=drafts.find(row=>String(row.id)===event.target.value);if(row)showDraft(row);});
        byId('norm-note-form').addEventListener('submit',async event=>{
            event.preventDefault();if(!doc)return;
            const form=event.currentTarget,button=form.querySelector('button[type="submit"]'),key=doc.id;
            const values=Object.fromEntries(new FormData(form));values.base_version=doc.latest_version?.id || null;button.disabled=true;
            try{await request(url('technical-notes/'),values);if(doc?.id===key){form.reset();await load(doc);message('Votre note technique est déposée. Le texte de la norme reste inchangé.');}}
            catch(error){message(error.message);}finally{button.disabled=false;}
        });
        byId('norm-notes').querySelector('[data-inea-prepare]').addEventListener('click',async event=>{
            if(!doc)return;const button=event.currentTarget,key=doc.id;button.disabled=true;
            try{const result=await request(url('assistance-drafts/'),{purpose:byId('norm-inea-purpose').value,use_ai:byId('norm-inea-use-ai').checked});if(doc?.id!==key)return;updateDrafts(result);showDraft(result);message('Brouillon préparé. Aucune modification n’a été appliquée à la norme.');}
            catch(error){message(error.message);}finally{button.disabled=false;}
        });
        byId('norm-notes').querySelectorAll('[data-inea-review]').forEach(button=>button.addEventListener('click',async()=>{
            if(!draft)return;const key=doc.id;button.disabled=true;
            try{const result=await request(url('assistance-drafts/'+draft.id+'/review/'),{status:button.dataset.ineaReview,comment:byId('norm-inea-comment').value,content:byId('norm-inea-text').value});if(doc?.id!==key)return;updateDrafts(result);showDraft(result);message('Relecture enregistrée. La norme et ses validations restent inchangées.');}
            catch(error){message(error.message);}finally{button.disabled=false;}
        }));
        root.CnetpNormNotes={getConsolidationSources(){return [...byId('norm-notes-list').querySelectorAll('[data-consolidation-note]:checked')].map(input=>Number(input.dataset.consolidationNote));},openFromSelection(excerpt){if(!doc)return;byId('norm-note-form').elements.content.value=excerpt?'Passage examiné : '+excerpt+'\n\nObservation : ':'';byId('norm-notes').scrollIntoView({behavior:'smooth',block:'start'});byId('norm-note-form').elements.content.focus();}};
    }
    if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})(window);
