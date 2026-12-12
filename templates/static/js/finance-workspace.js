/* Registre financier ST : données persistées et contrôle indépendant. */
(() => {
  'use strict';
  function init(root) {
    if (!root || root.dataset.ready === 'true') return;
    root.dataset.ready = 'true';
    const find = selector => root.querySelector(selector);
    const state = { records: [], total: 0, loaded: false, loading: false, edit: null };
    const canWrite = root.dataset.canWrite === 'true';
    const canConfirm = root.dataset.canConfirm === 'true';
    const actorId = Number(root.dataset.userId);
    const view = root.closest('.view-container');
    const status = find('[data-finance-status]');
    const editor = find('[data-finance-editor]');
    const form = find('[data-finance-form]');
    const fieldNames = { title: 'Intitulé', reference: 'Référence', source_reference: 'Justificatif ou source', amount: 'Montant', currency: 'Devise', movement: 'Mouvement', operation_date: 'Date' };
    const movement = value => value === 'ENGAGEMENT' ? 'Engagement' : 'Dépense';
    const decisionLabel = value => value === 'CONFIRMED' ? 'Confirmée' : value === 'REJECTED' ? 'À corriger' : 'À confirmer';
    const amount = (value, currency = '') => {
      const parts = String(value ?? '0').split('.');
      const whole = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, '\u202f');
      return `${whole},${(parts[1] || '').padEnd(2, '0')} ${currency}`.trim();
    };
    const date = value => value ? new Intl.DateTimeFormat('fr-FR').format(new Date(value + 'T12:00:00')) : 'Date non renseignée';
    const element = (tag, text, className) => {
      const node = document.createElement(tag);
      if (text !== undefined) node.textContent = text;
      if (className) node.className = className;
      return node;
    };
    function message(text, error = false) {
      status.textContent = text;
      status.classList.toggle('is-error', error);
      status.hidden = !text;
      status.setAttribute('role', error ? 'alert' : 'status');
    }
    function errorMessage(data, fallback) {
      if (typeof data?.detail === 'string') return data.detail;
      if (Array.isArray(data?.detail)) return data.detail.join(' ');
      if (data && typeof data === 'object') return Object.entries(data).map(([key, value]) => `${fieldNames[key] || key} : ${Array.isArray(value) ? value.join(' ') : value}`).join(' ');
      return fallback;
    }
    async function request(url, options = {}) {
      const headers = { Accept: 'application/json', ...(options.body ? { 'Content-Type': 'application/json' } : {}) };
      const token = document.cookie.split(';').map(part => part.trim()).find(part => part.startsWith('csrftoken='));
      if (token) headers['X-CSRFToken'] = decodeURIComponent(token.slice(10));
      const response = await fetch(url, { credentials: 'same-origin', ...options, headers });
      const data = await response.json().catch(() => null);
      if (!response.ok) throw new Error(errorMessage(data, `Opération refusée (${response.status}).`));
      return data;
    }
    function renderTotals(ledger) {
      for (const kind of ['ENGAGEMENT', 'DEPENSE']) {
        const box = find(`[data-finance-total="${kind}"]`);
        box.replaceChildren();
        const rows = ledger.filter(row => row.movement === kind);
        if (!rows.length) box.append(element('p', 'Aucune écriture confirmée', 'finance-empty-value'));
        for (const row of rows) box.append(element('p', amount(row.amount, row.currency), 'finance-total-value'));
      }
      find('[data-finance-pending]').textContent = String(state.records.filter(row => !row.versions[0]?.confirmation).length);
    }
    function openEditor(record = null) {
      if (!canWrite) return;
      form.reset();
      state.edit = record;
      const latest = record?.versions[0];
      for (const name of Object.keys(fieldNames)) {
        const input = form.elements.namedItem(name);
        input.value = name === 'reference' ? record?.reference || '' : latest?.[name] || '';
      }
      form.elements.namedItem('content').value = latest?.content || '';
      if (!latest) {
        const today = new Date();
        const local = new Date(today.getTime() - today.getTimezoneOffset() * 60000);
        form.elements.namedItem('operation_date').value = local.toISOString().slice(0, 10);
      }
      form.elements.namedItem('reference').readOnly = Boolean(record);
      find('[data-finance-form-title]').textContent = record ? `Nouvelle version · ${record.reference}` : 'Nouvelle écriture';
      find('[data-finance-form-hint]').textContent = record ? `La version ${record.revision} sera conservée. La correction devra être contrôlée à son tour.` : 'L’écriture sera enregistrée en attente d’un contrôle indépendant.';
      editor.hidden = false;
      editor.scrollIntoView({ behavior: 'smooth', block: 'start' });
      form.elements.namedItem(record ? 'title' : 'reference').focus();
    }
    function renderRecords() {
      const list = find('[data-finance-records]');
      list.replaceChildren();
      find('[data-finance-count]').textContent = state.total > state.records.length
        ? `${state.records.length} dernières écritures affichées sur ${state.total} accessibles`
        : `${state.records.length} écriture${state.records.length > 1 ? 's' : ''} visible${state.records.length > 1 ? 's' : ''}`;
      if (!state.records.length) {
        list.append(element('p', 'Aucune écriture financière dans votre périmètre. Les écritures créées apparaîtront ici avec leur version et leur contrôle.', 'finance-empty'));
        return;
      }
      for (const record of state.records) {
        const latest = record.versions[0];
        if (!latest) continue;
        const card = element('article', undefined, 'finance-record');
        const header = element('div', undefined, 'finance-record-heading');
        const title = element('div');
        title.append(element('p', `${record.reference} · version ${latest.number}`, 'finance-reference'), element('h4', latest.title));
        const badge = element('span', decisionLabel(latest.confirmation?.decision), `finance-badge ${latest.confirmation?.decision === 'CONFIRMED' ? 'is-confirmed' : latest.confirmation?.decision === 'REJECTED' ? 'is-returned' : ''}`);
        header.append(title, badge);
        const details = element('div', undefined, 'finance-record-details');
        details.append(element('p', `${movement(latest.movement)} · ${date(latest.operation_date)}`), element('strong', amount(latest.amount, latest.currency)));
        card.append(header, details, element('p', `Justificatif ou source : ${latest.source_reference}`, 'finance-source'));
        if (latest.content) card.append(element('p', latest.content, 'finance-notes'));
        if (latest.confirmation) card.append(element('p', `Contrôle : ${latest.confirmation.comment}`, 'finance-decision'));
        const actions = element('div', undefined, 'finance-actions');
        if (canWrite) {
          const edit = element('button', 'Créer une version corrigée', 'institutional-secondary');
          edit.type = 'button';
          edit.addEventListener('click', () => openEditor(record));
          actions.append(edit);
        }
        const history = element('details', undefined, 'finance-history');
        history.append(element('summary', `Historique · ${record.versions.length} version${record.versions.length > 1 ? 's' : ''}`));
        for (const version of record.versions) {
          const versionRow = element('div', undefined, 'finance-history-row');
          versionRow.append(element('strong', `Version ${version.number} · ${decisionLabel(version.confirmation?.decision)}`), element('p', `${version.title} · ${amount(version.amount, version.currency)}`), element('p', `Source : ${version.source_reference}`));
          if (version.confirmation) versionRow.append(element('p', version.confirmation.comment));
          history.append(versionRow);
        }
        card.append(actions, history);
        if (canConfirm && !latest.confirmation && latest.author_id !== actorId) {
          const control = element('details', undefined, 'finance-control');
          control.append(element('summary', 'Contrôler cette version'));
          const decisionForm = element('form', undefined, 'finance-control-form');
          const decisionLabelNode = element('label', 'Décision');
          const decisionSelect = element('select');
          decisionSelect.name = 'decision'; decisionSelect.required = true;
          for (const [value, label] of [['CONFIRMED', 'Confirmer'], ['REJECTED', 'Demander une correction']]) {
            const option = element('option', label); option.value = value; decisionSelect.append(option);
          }
          decisionLabelNode.append(decisionSelect);
          const commentLabel = element('label', 'Motif du contrôle');
          const comment = element('textarea'); comment.name = 'comment'; comment.required = true; comment.maxLength = 10000; comment.rows = 3;
          commentLabel.append(comment);
          const submit = element('button', 'Enregistrer le contrôle', 'institutional-primary'); submit.type = 'submit';
          decisionForm.append(decisionLabelNode, commentLabel, submit);
          decisionForm.addEventListener('submit', async event => {
            event.preventDefault();
            if (!decisionForm.reportValidity()) return;
            submit.disabled = true;
            try {
              await request(`/api/v1/st/records/${record.id}/confirm/`, { method: 'POST', body: JSON.stringify({ revision: record.revision, decision: decisionSelect.value, comment: comment.value }) });
              const refreshed = await load();
              message(refreshed ? 'Contrôle enregistré. Les totaux reflètent les versions confirmées.' : 'Contrôle enregistré. Actualisez pour retrouver le registre à jour.', !refreshed);
            } catch (error) { message(error.message, true); }
            finally { submit.disabled = false; }
          });
          control.append(decisionForm); card.append(control);
        } else if (canConfirm && !latest.confirmation && latest.author_id === actorId) card.append(element('p', 'Votre version doit être contrôlée par un autre chef habilité.', 'finance-source'));
        list.append(card);
      }
    }
    async function load() {
      if (state.loading) return;
      state.loading = true;
      const refresh = find('[data-finance-refresh]'); refresh.disabled = true;
      root.setAttribute('aria-busy', 'true');
      message('Chargement du registre financier…');
      try {
        const [records, summary] = await Promise.all([
          request('/api/v1/st/records/?kind=FINANCE'), request('/api/v1/st/records/finance-summary/'),
        ]);
        state.records = records.results;
        state.total = records.count;
        state.loaded = true;
        renderTotals(summary.ledger); renderRecords(); message('');
        find('[data-finance-updated]').textContent = `Actualisé à ${new Intl.DateTimeFormat('fr-FR', { hour: '2-digit', minute: '2-digit' }).format(new Date())}`;
        return true;
      } catch (error) {
        message(error.message, true);
        for (const box of root.querySelectorAll('[data-finance-total]')) box.replaceChildren(element('p', 'Indisponible', 'finance-empty-value'));
        find('[data-finance-pending]').textContent = '—';
        find('[data-finance-count]').textContent = 'Registre indisponible';
        find('[data-finance-records]').replaceChildren(element('p', 'Le registre n’a pas pu être chargé. Actualisez après vérification de votre accès.', 'finance-empty'));
        return false;
      } finally {
        state.loading = false; refresh.disabled = false; root.setAttribute('aria-busy', 'false');
      }
    }
    find('[data-finance-create]')?.addEventListener('click', () => openEditor());
    find('[data-finance-cancel]')?.addEventListener('click', () => { editor.hidden = true; find('[data-finance-create]')?.focus(); });
    find('[data-finance-refresh]').addEventListener('click', load);
    form?.addEventListener('submit', async event => {
      event.preventDefault();
      if (!form.reportValidity()) return;
      const submit = form.querySelector('[type="submit"]'); submit.disabled = true;
      const data = Object.fromEntries(new FormData(form).entries());
      data.kind = 'FINANCE';
      const editing = state.edit;
      if (editing) data.revision = editing.revision;
      try {
        await request(editing ? `/api/v1/st/records/${editing.id}/revise/` : '/api/v1/st/records/', { method: 'POST', body: JSON.stringify(data) });
        editor.hidden = true; state.edit = null;
        const refreshed = await load();
        message(refreshed ? 'Écriture enregistrée. Elle attend le contrôle indépendant du chef de pôle.' : 'Écriture enregistrée. Actualisez pour retrouver le registre à jour.', !refreshed);
        find('[data-finance-create]')?.focus();
      } catch (error) { message(error.message, true); }
      finally { submit.disabled = false; }
    });
    function activate() {
      if (!view?.classList.contains('hidden') && !state.loaded) load();
    }
    if (view) new MutationObserver(activate).observe(view, { attributes: true, attributeFilter: ['class'] });
    activate();
  }
  function initAll() { document.querySelectorAll('[data-finance-workspace]').forEach(init); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initAll);
  else initAll();
})();
