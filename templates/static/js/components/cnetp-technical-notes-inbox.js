(function (root) {
    'use strict';
    const $ = selector => document.querySelector('#technical-notes-workbench ' + selector)
        || document.querySelector('.tn-document-pane.is-workspace-focused ' + selector)
        || document.querySelector('#technical-note-contribution ' + selector);
    const el = (tag, text, cls) => { const node = document.createElement(tag); if (text != null) node.textContent = text; if (cls) node.className = cls; return node; };
    const labels = {OBSERVATION:'Observation',RECOMMENDATION:'Recommandation',PROPOSITION_ADAPTATION:'Proposition d’adaptation',DEMANDE_CLARIFICATION:'Demande de clarification',RAS:'RAS'};
    const resolutions = {PENDING:'À examiner',RETAINED:'Prise en compte',PARTIAL:'Partiellement prise en compte',NOT_RETAINED:'Non retenue',DISCUSSION:'À discuter en réunion'};
    let loadSequence=0;
    const state = {normeId:null, notes:[], inboxNotes:[], inboxMode:false, versions:[], note:null, version:null, capabilities:{}, edit:false, editor:null, selection:null, document:null};
    async function api(url, options={}) {
        const response = await root.fetchWithTimeout(url, options);
        const data = await response.json().catch(()=>({}));
        if (!response.ok) throw new Error(data.detail || Object.values(data).flat().join(' ') || 'Opération impossible.');
        return data;
    }
    function noteUrl(suffix='technical-notes/') { return `/api/v1/norms/${encodeURIComponent(state.normeId)}/${suffix}`; }
    function setMessage(text) { $('[data-tn-summary]').textContent=text; }
    function kindName(note) { return labels[note.kind] || note.kind; }
    function filteredNotes() {
        const q = $('[data-tn-search]').value.trim().toLocaleLowerCase('fr');
        const filter = $('[data-tn-filter]').value;
        return (state.inboxMode ? state.inboxNotes : state.notes).filter(note => {
            const done = note.resolution !== 'PENDING';
            if (filter === 'PENDING' && done || filter === 'DONE' && !done || filter === 'RAS' && note.kind !== 'RAS') return false;
            return !q || [note.norme_reference, note.norme_title, note.workgroup_label, note.author_name, note.clause_reference, note.content, note.justification, note.anchor?.excerpt].join(' ').toLocaleLowerCase('fr').includes(q);
        });
    }
    function renderList() {
        const list = $('[data-tn-list]'); list.replaceChildren();
        const rows = filteredNotes();
        if (!rows.length) { list.append(el('p','Aucune note ne correspond au filtre.','tn-empty')); return; }
        for (const note of rows) {
            const active=state.note?.id===note.id && String(state.normeId)===String(note.norme);
            const button = el('button',null,'tn-note-card' + (active ? ' is-active' : ''));
            button.type='button'; button.setAttribute('aria-pressed',String(active));
            const title = el('strong',`${note.norme_reference || note.norme} · ${note.norme_title || 'Norme'}`);
            title.title=`${note.norme_reference || ''} · ${note.norme_title || 'Norme'}`;
            button.append(title,el('span',`${note.workgroup_label || 'WG non renseigné'} · ${note.author_name || 'Expert'}`),el('small',resolutions[note.resolution] || note.resolution));
            button.addEventListener('click',()=>{
                if(state.inboxMode && String(state.normeId)!==String(note.norme)) {
                    state.document={id:note.norme,reference_number:note.norme_reference,title:note.norme_title};
                    load(note.norme,note.id,true);
                } else selectNote(note.id);
            });
            list.append(button);
        }
    }
    function renderDetail(note) {
        const box = $('[data-tn-detail]'); box.replaceChildren();
        if (!note) { box.append(el('p','Sélectionnez une note pour lire son contenu.')); return; }
        box.append(el('p',note.content,'tn-detail-content'));
        if (note.justification) { box.append(el('h4','Justification'),el('p',note.justification)); }
        if (note.references?.length) { box.append(el('h4','Références')); const ul=el('ul'); for (const ref of note.references) ul.append(el('li',typeof ref==='string'?ref:(ref.label || ref.url || JSON.stringify(ref)))); box.append(ul); }
        if(note.attachment_url){const link=el('a',note.attachment_name || 'Pièce jointe');link.href=note.attachment_url;link.target='_blank';link.rel='noopener';box.append(link);}
        for (const correction of note.corrections || []) {
            const item=el('details',null,'tn-correction');item.append(el('summary',`Correction par ${correction.author_name} · ${new Date(correction.created_at).toLocaleString('fr-FR')}`),el('p',`Motif : ${correction.reason}`),el('p',`Avant : ${correction.previous_content}`),el('p',`Après : ${correction.corrected_content}`));box.append(item);
        }
        if (state.capabilities.can_review_notes) {
            const form=el('form',null,'tn-review');
            const select=el('select'); for(const [value,label] of Object.entries(resolutions)){const option=el('option',label);option.value=value;select.append(option);} select.value=note.resolution;
            select.setAttribute('aria-label','Traitement de la note');
            const save=el('button','Enregistrer le traitement');save.type='submit';form.append(select,save);
            form.addEventListener('submit',async event=>{event.preventDefault();save.disabled=true;try{await api(noteUrl(`technical-notes/${note.id}/review/`),{method:'POST',headers:headers(),body:JSON.stringify({revision:note.revision,resolution:select.value})});await load(state.normeId,note.id);}catch(error){setMessage(error.message);}finally{save.disabled=false;}});box.append(form);
        }
        if (note.can_correct) {
            const correction=el('details',null,'tn-correct-form');correction.append(el('summary','Corriger cette note avec traçabilité'));
            const form=el('form');const content=el('textarea');content.value=note.content;content.required=true;content.rows=4;const why=el('input');why.placeholder='Motif obligatoire';why.required=true;const submit=el('button','Enregistrer la correction');submit.type='submit';form.append(content,why,submit);
            form.addEventListener('submit',async event=>{event.preventDefault();submit.disabled=true;try{await api(noteUrl(`technical-notes/${note.id}/correct/`),{method:'POST',headers:headers(),body:JSON.stringify({content:content.value,reason:why.value})});await load(state.normeId,note.id);}catch(error){setMessage(error.message);}finally{submit.disabled=false;}});correction.append(form);box.append(correction);
        }
    }
    function headers() { return {'Content-Type':'application/json','X-CSRFToken':root.getCookie('csrftoken')}; }
    function versionFor(note) { return state.versions.find(row=>String(row.id)===String(note?.version)) || state.versions[0] || null; }
    function showVersion(version) {
        state.version=version;state.edit=false;state.editor=null;
        const host=$('[data-tn-document]');host.replaceChildren();
        $('[data-tn-edit-actions]').hidden=true;
        $('[data-tn-edit]').hidden=!state.capabilities.can_write || !version;
        $('[data-tn-version]').textContent=version?`Version v${version.version_number}`:'Document initial';
        $('[data-tn-compare]').hidden=!version || version.version_number<2;
        $('[data-tn-source-version]').hidden=true;
        $('[data-tn-anchor-message]').textContent='Sélectionnez une note pour localiser le passage concerné.';
        if (!version) {host.append(el('p','Aucune version documentaire disponible.'));return;}
        const content=root.NormVersionHistory?.renderVersion ? root.NormVersionHistory.renderVersion(version) : el('div',version.content_plain || version.content || 'Aucun texte disponible.','tn-rich-content');
        content.classList.add('tn-rich-content');
        host.append(content);
    }
    function markAnchor(note) {
        const host=$('[data-tn-document]');if(window.CSS?.highlights)window.CSS.highlights.delete('tn-anchor');
        const anchor=note?.anchor;
        if(!anchor || !anchor.scope) { $('[data-tn-anchor-message]').textContent=note?.clause_reference ? `Ancienne note · référence : ${note.clause_reference}. Aucun ancrage exact n’est enregistré.` : 'Cette note historique ne possède pas d’ancrage structuré.'; return; }
        if(anchor.scope==='DOCUMENT') { $('[data-tn-anchor-message]').textContent='Cette note concerne l’ensemble de la norme.'; return; }
        if(String(anchor.version_id ?? note.version)!==String(state.version?.id)){$('[data-tn-anchor-message]').textContent=`Cette note est ancrée dans la version v${note.source_snapshot?.version_number || note.version}. Ouvrez la version d’origine pour consulter son passage exact.`;$('[data-tn-source-version]').hidden=false;return;}
        // Exact quote plus exact saved offsets are required. No fuzzy search fallback.
        const expected=String(anchor.excerpt || '');
        if(!expected || !Number.isInteger(anchor.start) || !Number.isInteger(anchor.end) || anchor.end<=anchor.start) { $('[data-tn-anchor-message]').textContent='Ancrage incomplet ; consultez l’extrait historique.';return; }
        const nodes=[];let text='';const blocks=new Set(['P','DIV','H1','H2','H3','H4','H5','LI','TR','BLOCKQUOTE','SECTION']);
        const collect=parent=>{for(const child of parent.childNodes){if(child.nodeType===Node.TEXT_NODE){nodes.push({node:child,start:text.length,end:text.length+child.nodeValue.length});text+=child.nodeValue;}else if(child.nodeType===Node.ELEMENT_NODE){const block=blocks.has(child.tagName);if(block&&text&&!text.endsWith('\n'))text+='\n';collect(child);if(block&&!text.endsWith('\n'))text+='\n';}}};collect(host);
        const start=anchor.start,end=anchor.end;
        if(text.slice(start,end)!==expected){$('[data-tn-anchor-message]').textContent='Le passage exact n’a pas pu être localisé dans cette version. L’extrait historique reste disponible à gauche.';return;}
        const first=nodes.find(row=>start>=row.start&&start<row.end),last=nodes.find(row=>end>row.start&&end<=row.end);
        if(!first||!last){$('[data-tn-anchor-message]').textContent='Le passage est réparti sur une structure non localisable avec certitude.';return;}
        const range=document.createRange();range.setStart(first.node,start-first.start);range.setEnd(last.node,end-last.start);
        try{
            if(window.CSS?.highlights && window.Highlight)window.CSS.highlights.set('tn-anchor',new Highlight(range));
            else if(first.node===last.node){const mark=document.createElement('mark');mark.className='tn-anchor-highlight';range.surroundContents(mark);}
            else{$('[data-tn-anchor-message]').textContent='Le navigateur ne peut pas encadrer ce passage multi-bloc ; l’extrait exact reste disponible à gauche.';return;}
            const block=range.startContainer.parentElement?.closest('p,h1,h2,h3,h4,h5,li,blockquote,td') || range.startContainer.parentElement;
            block?.scrollIntoView({behavior:'smooth',block:'center'});$('[data-tn-anchor-message]').textContent='Passage exact retrouvé dans la version d’origine.';
        }catch(error){$('[data-tn-anchor-message]').textContent='Le passage exact n’a pas pu être encadré ; l’extrait historique reste disponible à gauche.';}
    }
    async function selectNote(id) {
        const note=state.notes.find(row=>String(row.id)===String(id));if(!note)return;
        state.note=note;renderList();renderDetail(note);
        const version=versionFor(note);
        if(!version){$('[data-tn-document]').replaceChildren(el('p','La version d’origine n’est plus disponible.'));return;}
        if(String(state.version?.id)!==String(version.id)||state.edit)showVersion(version);
        markAnchor(note);
        const params=new URL(window.location.href);params.searchParams.set('tab','notes');params.searchParams.set('norme_id',state.normeId);params.searchParams.set('note_id',note.id);if(note.version)params.searchParams.set('version',note.version);history.replaceState(null,'',params);
        if(matchMedia('(max-width:699px)').matches) setMobilePanel('document');
    }
    function setMobilePanel(which) { const workbench=document.getElementById('technical-notes-workbench');if(workbench)workbench.dataset.panel=which;document.querySelectorAll('[data-tn-panel]').forEach(button=>button.setAttribute('aria-selected',String(button.dataset.tnPanel===which))); }
    function enterEdit() {
        if(!state.capabilities.can_write||!state.version)return;
        const host=$('[data-tn-document]');host.replaceChildren();const textarea=el('textarea');textarea.value=state.version.content || '';textarea.setAttribute('aria-label','Texte de la nouvelle version');host.append(textarea);
        const rich=root.CnetpRichText?.mount(textarea,{formatFor:()=>state.version.content_format || 'plain',imageDocumentId:()=>state.normeId});
        if(!rich){textarea.focus();}
        state.editor=rich;state.edit=true;root.CnetpNormNotesEditValue=()=>rich?.source?.() ?? textarea.value;
        $('[data-tn-edit]').hidden=true;$('[data-tn-edit-actions]').hidden=false;
        $('[data-tn-anchor-message]').textContent='Brouillon local de travail. L’enregistrement créera une nouvelle version et conservera les précédentes.';
    }
    async function saveVersion() {
        if(!state.capabilities.can_write||!state.version)return;
        const content=root.CnetpNormNotesEditValue?.();if(!content?.trim())return setMessage('Le contenu de la version ne peut pas être vide.');
        const save=$('[data-tn-save]');save.disabled=true;
        try{
            const noteIds=state.note?[state.note.id]:[];
            const version=await api(`/api/v1/norms/${state.normeId}/create_version/`,{method:'POST',headers:headers(),body:JSON.stringify({title:state.version.title,content,content_format:state.version.content_format || 'plain',base_version:state.version.id,comment:state.note?`Consolidation rattachée à la note ${state.note.id}`:'Consolidation des notes techniques',technical_note_ids:noteIds})});
            const selected=state.note;setMessage(`Version v${version.version_number} enregistrée. Les versions précédentes sont conservées.`);await load(state.normeId);
            if(selected){state.note=state.notes.find(note=>note.id===selected.id)||selected;renderList();renderDetail(state.note);showVersion(version);markAnchor(state.note);}
        }catch(error){setMessage(error.message);}finally{save.disabled=false;}
    }
    async function comparePrevious() {
        const version=state.version,normeId=state.normeId;
        if(!version||version.version_number<2||!normeId)return;
        try{
            root.sidebarState.selectedDocId=normeId;
            await root.loadModule('history');
            await root.initHistoryModule(normeId,{versionNumber:version.version_number});
        }catch(error){setMessage(error.message);}
    }
    function cancelEdit() {
        const current=root.CnetpNormNotesEditValue?.() || '';
        if(current.trim()!==String(state.version?.content||'').trim() && !window.confirm('Annuler les modifications non enregistrées ?'))return;
        if(state.note)selectNote(state.note.id);else showVersion(state.version);
    }
    async function loadInbox() {
        const loadTurn=++loadSequence;
        state.inboxMode=true;state.normeId=null;state.note=null;state.notes=[];state.versions=[];state.version=null;state.capabilities={};state.document=null;
        $('[data-tn-context-label]').textContent='SUIVI';
        $('[data-tn-norm-title]').textContent='Notes techniques de vos groupes de travail';
        $('[data-tn-version]').textContent='';
        $('[data-tn-edit]').hidden=true;
        $('[data-tn-rights]').textContent='Sélectionnez une note pour consulter la norme et son traitement.';
        $('[data-tn-meeting-points]').hidden=true;
        $('[data-tn-detail]').replaceChildren(el('p','Sélectionnez une note pour lire son contenu.'));
        $('[data-tn-document]').replaceChildren(el('p','Sélectionnez une note pour afficher la norme associée.'));
        $('[data-tn-anchor-message]').textContent='Aucune norme sélectionnée.';
        setMobilePanel('notes');setMessage('Chargement des notes…');
        const params=new URL(location.href);params.searchParams.set('tab','notes');for(const key of ['norme_id','note_id','version'])params.searchParams.delete(key);history.replaceState(null,'',params);
        try {
            const data=await api('/api/v1/norms/technical-notes-inbox/');if(loadTurn!==loadSequence)return;
            state.inboxNotes=data.results || [];
            setMessage(`${state.inboxNotes.length} note(s) dans vos groupes de travail.`);
            renderList();
        } catch(error) {if(loadTurn!==loadSequence)return;setMessage(error.message);$('[data-tn-list]').replaceChildren(el('p',error.message,'tn-empty'));}
    }
    async function load(normeId,selectedId=null,keepInbox=false) {
        if(!normeId)return;
        const loadTurn=++loadSequence,id=String(normeId),path='/api/v1/norms/'+encodeURIComponent(id)+'/';
        state.inboxMode=Boolean(keepInbox && state.inboxMode);
        $('[data-tn-context-label]').textContent='NORME';
        if(state.normeId!==id){state.note=null;if(document.querySelector('.tn-document-pane.is-workspace-focused'))root.CnetpEditorFocus?.close(false,false);}
        state.normeId=id;setMessage('Chargement des notes et versions…');
        $('[data-tn-edit]').hidden=true;
        try{
            await api(path+'notes-workspace/');if(loadTurn!==loadSequence)return;
            const [noteData,versions]=await Promise.all([api(path+'technical-notes/'),api(path+'versions/?per_page=100')]);
            if(loadTurn!==loadSequence)return;
            state.notes=noteData.results || [];state.capabilities=noteData.capabilities || {};
            state.versions=(Array.isArray(versions)?versions:versions.results || []).sort((a,b)=>b.version_number-a.version_number);
            const current=state.versions[0];$('[data-tn-norm-title]').textContent=`${state.document?.reference_number || state.normeId} · ${state.document?.title || 'Norme'}`;
            showVersion(current);renderList();
            const status=await api(path+'editorial-status/');if(loadTurn!==loadSequence)return;
            const treated=state.notes.filter(row=>row.resolution!=='PENDING').length,ras=state.notes.filter(row=>row.kind==='RAS').length;
            setMessage(state.inboxMode ? `${state.inboxNotes.length} note(s) dans vos groupes de travail.` : `${status.received || 0} participant(s) reçu(s) · ${status.expected || 0} attendu(s) · ${ras} RAS · ${state.notes.length-treated} non traitée(s) · ${treated} traitée(s)` + (Array.isArray(status.missing) ? ` · ${status.missing.length} sans réponse` : '') + ` · ${(status.discussion || []).length} point(s) à discuter`);
            const discussion=$('[data-tn-meeting-points]'),discussionList=discussion?.querySelector('ul');
            if(discussionList){
                discussionList.replaceChildren();
                for(const point of status.discussion || [])discussionList.append(el('li',`${point.clause_reference || 'Note '+point.id} · ${String(point.content || '').slice(0,180)}`));
                discussion.hidden=state.inboxMode || !(status.discussion || []).length;
            }
            $('[data-tn-rights]').textContent=state.capabilities.can_write?'Rédaction autorisée au secrétaire habilité.':(state.capabilities.read_only_reason || 'Lecture et traitement selon votre mandat.');
            $('[data-tn-edit]').hidden=!state.capabilities.can_write || !state.version;
            const target=selectedId || new URLSearchParams(location.search).get('note_id');if(target)await selectNote(target);
        }catch(error){if(loadTurn!==loadSequence)return;setMessage(error.message);$('[data-tn-list]').replaceChildren(el('p',error.message,'tn-empty'));}
    }
    async function openTarget(normeId,noteId,versionId) {
        if(!root.CNETP_NOTES_WORKSPACE_ACCESS){await root.loadModule('editor');root.sidebarSelect?.('doc',String(normeId));return;}
        await root.loadModule('notes');
        root.sidebarSelect?.('doc',String(normeId));
        await load(normeId,noteId);
        if(versionId){const note=state.notes.find(row=>String(row.id)===String(noteId));if(note&&String(note.version)!==String(versionId))setMessage('La notification demande une version différente de celle rattachée à la note.');}
    }
    function init() {
        if(!document.getElementById('technical-notes-workbench'))return;
        setMobilePanel('notes');
        $('[data-tn-search]').addEventListener('input',renderList);$('[data-tn-filter]').addEventListener('change',renderList);
        $('[data-tn-refresh]').addEventListener('click',()=>state.inboxMode ? loadInbox() : load(state.normeId,state.note?.id));
        $('[data-tn-edit]').addEventListener('click',enterEdit);$('[data-tn-cancel]').addEventListener('click',cancelEdit);$('[data-tn-save]').addEventListener('click',saveVersion);
        $('[data-tn-compare]')?.addEventListener('click',comparePrevious);$('[data-tn-source-version]')?.addEventListener('click',()=>state.note&&selectNote(state.note.id));
        document.querySelectorAll('[data-tn-panel]').forEach(button=>button.addEventListener('click',()=>setMobilePanel(button.dataset.tnPanel)));
        const noteForm=$('[data-tn-submit-form]');
        noteForm.elements.kind.addEventListener('change',()=>{const ras=noteForm.elements.kind.value==='RAS';noteForm.elements.content.required=!ras;noteForm.elements.justification.required=!ras;if(ras&&!noteForm.elements.content.value)noteForm.elements.content.value='RAS — aucun point à signaler sur la version examinée.';});
        $('[data-tn-note-cancel]').addEventListener('click',()=>{ $('[data-tn-submit-form]').reset();$('[data-tn-submit-form]').hidden=true;state.selection=null; });
        $('[data-tn-submit-form]').addEventListener('submit',async event=>{
            event.preventDefault();const form=event.currentTarget,button=form.querySelector('[type="submit"]');button.disabled=true;
            try{const formData=new FormData(form);const whole=formData.has('whole_document');if(!whole&&!state.selection)throw new Error('Sélectionnez un passage ou cochez « Cette note concerne l’ensemble de la norme ».');const anchor=whole?{scope:'DOCUMENT'}:{...state.selection,scope:'SELECTION',version_id:state.selection.version_id || state.versions[0]?.id};
                const refs=String(formData.get('references_text')||'').split('\n').map(value=>value.trim()).filter(Boolean).map(label=>({label}));
                const created=await api(noteUrl(),{method:'POST',headers:headers(),body:JSON.stringify({kind:formData.get('kind'),content:formData.get('content'),justification:formData.get('justification'),references:refs,clause_reference:formData.get('clause_reference'),base_version:state.versions[0]?.id ?? null,anchor})});
                form.reset();form.elements.content.required=true;form.elements.justification.required=true;form.hidden=true;state.selection=null;setMessage('Note transmise au secrétaire du groupe de travail.');
                await load(state.normeId,created.id);
            }catch(error){setMessage(error.message);}finally{button.disabled=false;}
        });
        root.addEventListener('norme:loaded',event=>{if(state.inboxMode)return;state.document=event.detail;if(root.sidebarState?.activeTab==='notes')load(event.detail.id);});
        root.initTechnicalNotesModule=(id)=>{state.document=String(state.document?.id)===String(id)?state.document:null;return load(id);};root.initTechnicalNotesInbox=loadInbox;root.openTechnicalNoteTarget=openTarget;
        root.CnetpNormNotes={openFromSelection(raw,range){root.openSelectionComposer?.('note',raw,range);}};
        root.addEventListener('technical-notes:open',event=>openTarget(event.detail.normeId,event.detail.noteId,event.detail.versionId));
    }
    if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
})(window);
