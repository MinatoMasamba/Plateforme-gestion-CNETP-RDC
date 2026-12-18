(() => {
  'use strict';

  const state = window.chatState;
  if (!state) return;
  state.myId = String(window.CNETP_CURRENT_USER_ID || state.myId || '');
  const container = document.getElementById('messages-container');
  if (!container) return;

  const csrf = () => (document.cookie.split('; ').find(item => item.startsWith('csrftoken=')) || '').split('=').slice(1).join('=');
  const escapeHtml = value => String(value || '').replace(/[&<>"']/g, ch => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
  const selectionContext = () => window.getEditorSelectionContext?.() || {};

  function rebuildBubble(row, message) {
    const bubble = row.firstElementChild;
    if (!bubble) return;
    const mine = String(message.sender_id || message.sender || message.senderId || '') === String(state.myId);
    row.className = `flex w-full ${mine ? 'justify-end' : 'justify-start'}`;
    bubble.className = `max-w-[85%] rounded-lg px-3.5 py-2.5 text-xs leading-relaxed border ${mine ? 'bg-[#0095c9] border-[#0085b4] text-white' : 'bg-white border-slate-200 text-slate-800 dark:bg-slate-900/80 dark:border-white/10 dark:text-slate-200'}`;

    const excerpt = String(message.clause_excerpt || message.clauseExcerpt || '').trim();
    const bodyText = String(message.content || message.text || '').replace(/^📋 Clause partagée \[[^\]]*\]\s*(«[\s\S]*?»)?\s*/, '').trim();
    const rawCode = String(message.clause_code || message.clauseCode || '').trim();
    const code = rawCode && rawCode !== 'undefined' ? rawCode : 'Norme';
    const isLinked = !!(message.is_clause_share || message.isClauseShare || message.is_technical_note);
    let html = '';
    if (isLinked) {
      const label = message.is_technical_note ? 'Note technique' : 'Extrait partagé';
      html += `<div class="mb-2 rounded-md border-l-2 p-2.5 ${mine ? 'border-[#fff24b] bg-white/10' : 'border-l-[#fff24b] border-slate-200 bg-slate-50 dark:bg-black/30 dark:border-white/10'}">` +
        `<div class="flex items-center gap-1.5 text-[9px] font-bold uppercase tracking-wider ${mine ? 'text-white/90' : 'text-blue-700 dark:text-blue-300'}">${escapeHtml(label)} · ${escapeHtml(code)}</div>` +
        (excerpt ? `<blockquote class="mt-1.5 text-[10.5px] leading-normal whitespace-pre-wrap ${mine ? 'text-white/90' : 'text-slate-600 dark:text-slate-300'}">“${escapeHtml(excerpt)}”</blockquote>` : '') +
      `</div>`;
    }
    if (bodyText) html += `<p class="whitespace-pre-wrap">${escapeHtml(bodyText)}</p>`;
    if (message.attachment_url && message.attachment_name) {
      html += `<a class="mt-2 flex items-center gap-1.5 text-[10.5px] font-semibold underline underline-offset-2 ${mine ? 'text-white' : 'text-blue-700 dark:text-blue-300'}" href="${escapeHtml(message.attachment_url)}" target="_blank" rel="noopener">+ ${escapeHtml(message.attachment_name)}</a>`;
    }
    const timeValue = message.timestamp || '';
    let timeText = String(timeValue);
    try { if (String(timeValue).includes('T')) timeText = new Date(timeValue).toLocaleTimeString('fr-FR', {hour:'2-digit', minute:'2-digit'}); } catch (_) {}
    html += `<div class="mt-1 text-right text-[8.5px] ${mine ? 'text-white/70' : 'text-slate-400'}">${escapeHtml(timeText)}</div>`;
    bubble.innerHTML = html;
  }

  function polishMessages() {
    const messages = state.messages[String(state.activeContactId)] || [];
    Array.from(container.children).forEach((row, index) => {
      if (messages[index]) rebuildBubble(row, messages[index]);
    });
  }

  async function postMessage(formData) {
    const response = await window.fetchWithTimeout('/api/v1/messages/', {
      method: 'POST', headers: {'X-CSRFToken': csrf(), 'X-Requested-With': 'XMLHttpRequest'}, body: formData,
    });
    if (!response.ok) {
      const detail = await response.text();
      throw new Error(detail || 'Échec de l’envoi');
    }
    return response.json();
  }

  window.shareClauseToChat = async (recipientId, code, excerpt, comment, metadata = {}) => {
    const form = new FormData();
    form.append('receiver_id', String(recipientId));
    form.append('content', String(comment || '').trim() || 'Extrait partagé pour examen.');
    form.append('is_clause_share', 'true');
    form.append('clause_code', code || 'Norme');
    form.append('clause_excerpt', excerpt || '');
    if (metadata.documentId) form.append('source_document', String(metadata.documentId));
    if (metadata.start != null) form.append('selection_start', String(metadata.start));
    if (metadata.end != null) form.append('selection_end', String(metadata.end));
    if (metadata.file) form.append('attachment', metadata.file);
    const message = await postMessage(form);
    const id = String(recipientId);
    state.messages[id] ||= [];
    state.messages[id].push(message);
    if (state.renderedSignature) state.renderedSignature[id] = '';
    if (!state.isOpen) await window.openMessagingWidget();
    await window.setActiveContact(id);
    requestAnimationFrame(polishMessages);
    return message;
  };

  const style = document.createElement('style');
  style.textContent = `
    .cnetp-selection-dialog::backdrop{background:rgba(15,23,42,.38)}
    .cnetp-selection-dialog{width:min(520px,calc(100vw - 24px));border:1px solid #dbe3ec;border-radius:10px;padding:0;background:#fff;color:#0f172a}
    .cnetp-selection-dialog form{padding:18px}.cnetp-selection-head{display:flex;align-items:flex-start;justify-content:space-between;gap:14px;margin-bottom:14px}
    .cnetp-selection-head h2{font-size:14px;font-weight:800;margin:0}.cnetp-selection-head p{font-size:11px;color:#64748b;margin:3px 0 0}
    .cnetp-selection-close{border:0;background:transparent;color:#64748b;font-size:22px;line-height:1;cursor:pointer}
    .cnetp-selection-excerpt{max-height:112px;overflow:auto;border-left:3px solid #fff24b;background:#f8fafc;padding:10px 12px;font-size:11px;line-height:1.55;white-space:pre-wrap;margin-bottom:13px}
    .cnetp-selection-label{display:block;font-size:10px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:#64748b;margin:10px 0 5px}
    .cnetp-selection-input,.cnetp-selection-textarea,.cnetp-selection-select{width:100%;border:1px solid #cbd5e1;border-radius:6px;background:#fff;color:#0f172a;font-size:12px;padding:9px 10px}
    .cnetp-selection-textarea{min-height:82px;resize:vertical}.cnetp-selection-actions{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-top:14px}
    .cnetp-selection-file{display:flex;align-items:center;gap:8px;min-width:0}.cnetp-selection-file button{width:34px;height:34px;border:1px solid #cbd5e1;border-radius:6px;background:#f8fafc;font-size:20px;cursor:pointer}
    .cnetp-selection-file span{font-size:10px;color:#64748b;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:180px}
    .cnetp-selection-submit{border:1px solid #0085b4;border-radius:6px;background:#0095c9;color:#fff;font-size:11px;font-weight:800;padding:9px 15px;cursor:pointer}
    .dark .cnetp-selection-dialog{background:#0f172a;border-color:#334155;color:#f8fafc}.dark .cnetp-selection-excerpt{background:#020617}.dark .cnetp-selection-input,.dark .cnetp-selection-textarea,.dark .cnetp-selection-select{background:#020617;border-color:#334155;color:#f8fafc}.dark .cnetp-selection-file button{background:#111827;border-color:#334155;color:#e2e8f0}
    .cnetp-tech-notes{border:1px solid #dbe3ec;border-radius:8px;padding:14px;background:#fff}.dark .cnetp-tech-notes{background:#101722;border-color:#293548}
    .cnetp-tech-notes h3{font-size:11px;font-weight:800;text-transform:uppercase;letter-spacing:.05em;margin:0 0 8px}.cnetp-tech-note{padding:9px 0;border-top:1px solid #e2e8f0}.cnetp-tech-note:first-of-type{border-top:0}.cnetp-tech-note blockquote{font-size:10px;color:#64748b;border-left:2px solid #fff24b;padding-left:7px;margin:0 0 5px}.cnetp-tech-note p{font-size:11px;line-height:1.45;margin:0}
    @media (max-width:640px){.cnetp-selection-actions{align-items:flex-end}.cnetp-selection-file span{max-width:120px}}
    @media (prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;transition-duration:.01ms!important;scroll-behavior:auto!important}}
  `;
  document.head.appendChild(style);

  const dialog = document.createElement('dialog');
  dialog.className = 'cnetp-selection-dialog';
  dialog.innerHTML = `<form method="dialog"><div class="cnetp-selection-head"><div><h2 id="cnetp-selection-title">Partager la sélection</h2><p id="cnetp-selection-reference"></p></div><button type="button" class="cnetp-selection-close" aria-label="Fermer">×</button></div><div class="cnetp-selection-excerpt"></div><div data-selection-recipient><label class="cnetp-selection-label">Expert destinataire</label><select class="cnetp-selection-select"></select></div><label class="cnetp-selection-label" data-comment-label>Commentaire</label><textarea class="cnetp-selection-textarea" placeholder="Ajoutez votre commentaire…"></textarea><div class="cnetp-selection-actions"><div class="cnetp-selection-file"><button type="button" title="Ajouter une pièce jointe">+</button><span>Aucune pièce jointe</span><input type="file" hidden></div><button type="button" class="cnetp-selection-submit">Envoyer</button></div></form>`;
  document.body.appendChild(dialog);

  const closeBtn = dialog.querySelector('.cnetp-selection-close');
  const recipientBox = dialog.querySelector('[data-selection-recipient]');
  const recipientSelect = dialog.querySelector('select');
  const textArea = dialog.querySelector('textarea');
  const fileInput = dialog.querySelector('input[type=file]');
  const fileName = dialog.querySelector('.cnetp-selection-file span');
  const submit = dialog.querySelector('.cnetp-selection-submit');
  let activeMode = 'share';
  let activeSelection = null;
  let activeContext = null;

  closeBtn.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.querySelector('.cnetp-selection-file button').addEventListener('click', () => fileInput.click());
  fileInput.addEventListener('change', () => { fileName.textContent = fileInput.files[0]?.name || 'Aucune pièce jointe'; });

  function populateRecipients() {
    recipientSelect.innerHTML = `<option value="">Choisir un expert…</option>` + (state.contacts || []).map(contact => `<option value="${escapeHtml(contact.id)}">${escapeHtml(contact.name)}</option>`).join('');
    if (state.activeContactId) recipientSelect.value = String(state.activeContactId);
  }

  async function refreshTechnicalNotes() {
    const context = selectionContext();
    if (!context.documentId) return;
    try {
      const responses = await Promise.allSettled([
        window.fetchWithTimeout(`/api/v1/messages/?source_document_id=${encodeURIComponent(context.documentId)}&technical_notes=1`),
        window.fetchWithTimeout(`/api/v1/norms/${encodeURIComponent(context.documentId)}/technical-notes/`),
      ]);
      const notes=[];
      for(const row of responses){if(row.status!=='fulfilled'||!row.value.ok)continue;const payload=await row.value.json();notes.push(...(Array.isArray(payload)?payload:payload.results || []).map(note=>({...note,clause_excerpt:note.clause_excerpt || note.anchor?.excerpt || ''})));}
      if(selectionContext().documentId!==context.documentId)return;
      let panel = document.getElementById('cnetp-technical-notes');
      if (!panel) {
        panel = document.createElement('section'); panel.id = 'cnetp-technical-notes'; panel.className = 'cnetp-tech-notes';
        document.getElementById('editor-right-col')?.appendChild(panel);
      }
      panel.innerHTML = `<h3>Notes techniques liées (${notes.length})</h3>` + notes.map(note => `<article class="cnetp-tech-note"><blockquote>“${escapeHtml(note.clause_excerpt || '')}”</blockquote><p>${escapeHtml(note.content)}</p>${note.attachment_url ? `<a class="text-[10px] text-blue-600 underline" href="${escapeHtml(note.attachment_url)}">+ ${escapeHtml(note.attachment_name || 'Pièce jointe')}</a>` : ''}</article>`).join('');
    } catch (error) { console.warn('Notes techniques indisponibles:', error); }
  }

  window.openSelectionComposer = async (mode, excerpt, anchor) => {
    activeMode = mode;
    activeSelection = Object.assign({excerpt}, anchor || selectionContext().anchor || {});
    const context = selectionContext();
    activeContext = {...context};
    if(mode==='note' && (!context.documentId || !String(excerpt || '').trim()))return;
    dialog.querySelector('.cnetp-selection-excerpt').textContent = excerpt;
    dialog.querySelector('#cnetp-selection-reference').textContent = `${context.reference || 'Norme'} · sélection ancrée`;
    dialog.querySelector('#cnetp-selection-title').textContent = mode === 'note' ? 'Ajouter une note technique' : 'Partager la sélection';
    dialog.querySelector('[data-comment-label]').textContent = mode === 'note' ? 'Note technique' : 'Commentaire';
    recipientBox.hidden = mode === 'note';
    submit.textContent = mode === 'note' ? 'Enregistrer la note' : 'Envoyer';
    textArea.value = ''; fileInput.value = ''; fileName.textContent = 'Aucune pièce jointe';
    populateRecipients();
    if (typeof dialog.showModal === 'function') dialog.showModal(); else dialog.setAttribute('open', '');
    await refreshTechnicalNotes();
    requestAnimationFrame(() => textArea.focus());
  };

  submit.addEventListener('click', async () => {
    const context = activeContext || selectionContext();
    const comment = textArea.value.trim();
    const file = fileInput.files[0];
    if (!comment && activeMode === 'note') { textArea.focus(); return; }
    if (activeMode === 'share' && !recipientSelect.value) { recipientSelect.focus(); return; }
    submit.disabled = true;
    try {
      if (activeMode === 'share') {
        await window.shareClauseToChat(recipientSelect.value, context.reference || 'Norme', activeSelection.excerpt, comment, {
          documentId: context.documentId, start: activeSelection.index, end: activeSelection.index + activeSelection.length, file,
        });
      } else {
        const form = new FormData();
        const excerpt=String(activeSelection.excerpt || ''),start=Number(activeSelection.index || 0);
        form.append('content',comment);form.append('kind','OBSERVATION');
        form.append('base_version',context.versionId == null ? '' : String(context.versionId));
        form.append('anchor',JSON.stringify({scope:'SELECTION',excerpt,start,end:start+excerpt.length,version_id:context.versionId}));
        if (file) form.append('attachment', file);
        const response=await window.fetchWithTimeout(`/api/v1/norms/${context.documentId}/technical-notes/`,{method:'POST',headers:{'X-CSRFToken':csrf()},body:form});
        const result=await response.json();
        if(!response.ok)throw new Error(result.detail || Object.values(result).flat().join(' ') || 'Enregistrement impossible.');
        window.dispatchEvent(new CustomEvent('technical-note:created',{detail:{normeId:context.documentId,noteId:result.id}}));
        await refreshTechnicalNotes();
      }
      dialog.close();
    } catch (error) {
      window.showAppToast?.(error.message || 'Enregistrement impossible.', 'warning');
      console.error('Selection action:', error);
    } finally { submit.disabled = false; }
  });

  let scheduled = false;
  const observer = new MutationObserver(() => {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(() => { scheduled = false; polishMessages(); });
  });
  observer.observe(container, {childList: true});
  polishMessages();
  window.addEventListener('norme:loaded',refreshTechnicalNotes);
  setTimeout(refreshTechnicalNotes, 600);
})();
