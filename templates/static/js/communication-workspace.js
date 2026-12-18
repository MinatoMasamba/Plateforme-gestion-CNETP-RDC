/* Envois SC/GT : les autorisations et destinataires restent contrôlés par l'API. */
(() => {
  'use strict';
  function mount() {
    const root = document.querySelector('[data-communication-workspace]');
    if (!root || root.dataset.mounted) return;
    root.dataset.mounted = 'true';
    const $ = selector => root.querySelector(selector);
    const node = (tag, text, className) => {
      const element = document.createElement(tag);
      if (text !== undefined) element.textContent = text;
      if (className) element.className = className;
      return element;
    };
    const userId = Number(root.dataset.currentUser);
    const state = {ready: false, loading: null, canSend: false, offset: 0, count: 0,
      rows: [], targets: [], reports: [], selected: null, requestKey: null, busy: false, listRequest: 0, loadedAt: null};
    const stamp = value => {
      const date = value ? new Date(value) : null;
      return date && !Number.isNaN(date.getTime()) ? date.toLocaleString('fr-FR', {dateStyle: 'short', timeStyle: 'short'}) : 'Date indisponible';
    };
    const flatten = value => typeof value === 'string' ? value : Array.isArray(value)
      ? value.map(flatten).join(' · ') : value && typeof value === 'object'
        ? Object.entries(value).map(([key, item]) => `${key} : ${flatten(item)}`).join(' · ') : '';
    function notice(text, error = false) {
      const box = $('[data-comm-message]');
      box.textContent = text; box.hidden = !text;
      box.classList.toggle('is-error', error);
      box.setAttribute('role', error ? 'alert' : 'status');
    }
    function token() {
      const cookie = document.cookie.split('; ').find(item => item.startsWith('csrftoken='));
      return cookie ? decodeURIComponent(cookie.slice('csrftoken='.length)) : '';
    }
    async function request(url, options = {}, binary = false) {
      if (!url.startsWith('/api/v1/')) throw new Error('Document inaccessible depuis ce parcours.');
      const method = options.method || 'GET';
      const headers = {...options.headers};
      if (method !== 'GET') headers['X-CSRFToken'] = token();
      const response = await (window.fetchWithTimeout || window.fetch.bind(window))(url, {
        ...options, method, headers, credentials: 'same-origin',
      });
      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        const error = new Error(flatten(data.detail || data) || `Opération refusée (${response.status}).`);
        error.status = response.status; throw error;
      }
      return binary ? response.blob() : response.json();
    }
    function option(select, label, value, disabled = false) {
      const item = new Option(label, value); item.disabled = disabled; select.add(item);
    }
    function counts(dispatch) {
      return (dispatch.recipients || []).reduce((result, delivery) => {
        result[delivery.email_status] = (result[delivery.email_status] || 0) + 1;
        return result;
      }, {});
    }
    function populateDocuments() {
      const select = $('[data-comm-existing]'); const previous = select.value;
      select.replaceChildren(new Option('Choisir un document accessible', ''));
      state.rows.filter(row => row.attachment).forEach(row => {
        option(select, `Pièce · ${row.attachment.name} — ${row.subject}`, `dispatch:${row.id}`);
      });
      state.reports.forEach(report => (report.versions || []).forEach(version => {
        option(select, `Rapport · ${version.title || report.reference} — v${version.number}`, `report:${report.id}:${version.number}`);
      }));
      if ([...select.options].some(item => item.value === previous)) select.value = previous;
      $('[data-comm-documents-note]').textContent = select.options.length > 1
        ? 'Uniquement les pièces des envois de cette page et les versions de rapports auxquelles vous avez accès.'
        : 'Aucun document accessible dans cette page ou vos rapports. Vous pouvez joindre un fichier de cet appareil.';
    }
    function populateTargets() {
      const select = $('[data-comm-target]');
      select.replaceChildren(new Option('Choisir une SC ou un GT', ''));
      state.targets.forEach(target => {
        option(select, `${target.type} · ${target.code} — ${target.label}${target.sendable ? '' : ' · indisponible'}`,
          `${target.type}:${target.id}`, !target.sendable);
      });
      const sendable = state.targets.filter(target => target.sendable).length;
      $('[data-comm-access]').textContent = sendable
        ? 'Votre mandat permet de préparer un envoi aux cibles disponibles.'
        : 'Aucune cible ne possède actuellement des destinataires confirmés. Aucun envoi ne peut être effectué.';
      $('[data-comm-access]').classList.toggle('is-denied', !sendable);
      state.canSend = sendable > 0;
      $('[data-comm-fields]').disabled = !state.canSend;
    }
    function renderHistory() {
      const box = $('[data-comm-list]'); box.replaceChildren();
      state.rows.forEach(row => {
        const button = node('button', undefined, `comm-row${state.selected?.id === row.id ? ' is-selected' : ''}`);
        button.type = 'button'; button.dataset.commDispatch = row.id;
        button.setAttribute('aria-pressed', String(state.selected?.id === row.id));
        const top = node('div', undefined, 'comm-row-top');
        top.append(node('span', `${row.sender_id === userId ? 'Envoyé' : 'Reçu'} · ${row.target.code}`));
        const date = node('time', stamp(row.created_at)); date.dateTime = row.created_at; top.append(date);
        button.append(top, node('h4', row.subject), node('p', `${row.sender_name} → ${row.target.label}`));
        const badges = node('div', undefined, 'comm-statuses'); const emailCounts = counts(row);
        badges.append(node('span', `${row.recipient_count} dépôt(s) interne(s)`, 'comm-badge'));
        if (row.read_count !== null) badges.append(node('span', `${row.read_count} lecture(s) confirmée(s)`, 'comm-badge'));
        if (emailCounts.FAILED) badges.append(node('span', `${emailCounts.FAILED} e-mail(s) en échec`, 'comm-badge'));
        if (row.attachment) badges.append(node('span', 'Pièce jointe', 'comm-badge'));
        button.append(badges); button.addEventListener('click', () => openDetail(row.id)); box.append(button);
      });
      if (!state.rows.length) box.append(node('p', 'Aucun envoi accessible pour ce filtre.', 'comm-empty'));
      $('[data-comm-total]').textContent = String(state.count);
      $('[data-comm-previous]').disabled = state.offset === 0;
      $('[data-comm-next]').disabled = state.offset + state.rows.length >= state.count;
      $('[data-comm-page]').textContent = state.count ? `${state.offset + 1}–${state.offset + state.rows.length} sur ${state.count}` : 'Aucun résultat';
      $('[data-comm-export]').disabled = !state.rows.length;
    }
    async function loadHistory() {
      const sequence = ++state.listRequest;
      const query = new URLSearchParams({limit: '25', offset: String(state.offset), direction: $('[data-comm-direction]').value});
      if ($('[data-comm-search]').value.trim()) query.set('search', $('[data-comm-search]').value.trim());
      if ($('[data-comm-from]').value) query.set('date_from', $('[data-comm-from]').value);
      if ($('[data-comm-to]').value) query.set('date_to', $('[data-comm-to]').value);
      $('[data-comm-list]').setAttribute('aria-busy', 'true');
      try {
        const data = await request(`/api/v1/communications/?${query}`);
        if (sequence !== state.listRequest) return;
        state.rows = data.results || []; state.count = data.count || 0; state.loadedAt = new Date();
        const source = $('[data-comm-source]');
        source.textContent = `Source : transmissions accessibles · Actualisé le ${state.loadedAt.toLocaleString('fr-FR', {dateStyle: 'medium', timeStyle: 'short'})}`;
        source.hidden = false;
        renderHistory(); populateDocuments();
      } finally {
        if (sequence === state.listRequest) $('[data-comm-list]').setAttribute('aria-busy', 'false');
      }
    }
    const emailLabels = {PENDING: 'E-mail en attente', SENDING: 'Envoi de l’e-mail en cours',
      SENT: 'Accepté par le serveur e-mail', FAILED: 'Échec de l’e-mail', SKIPPED: 'E-mail non envoyé'};
    function renderDetail() {
      const row = state.selected; if (!row) return;
      $('[data-comm-detail]').hidden = false;
      $('[data-comm-detail-target]').textContent = `${row.target.type} · ${row.target.code} — ${row.target.label}`;
      $('[data-comm-detail-subject]').textContent = row.subject;
      $('[data-comm-detail-meta]').textContent = `Transmis par ${row.sender_name} le ${stamp(row.created_at)}`;
      $('[data-comm-detail-body]').textContent = row.body || 'Transmission documentaire sans message complémentaire.';
      const attachment = $('[data-comm-detail-attachment]'); attachment.hidden = !row.attachment;
      if (row.attachment) {
        attachment.href = row.attachment.download_url; attachment.querySelector('span').textContent = row.attachment.name;
      } else attachment.removeAttribute('href');
      const summaries = $('[data-comm-delivery-summary]'); summaries.replaceChildren();
      const emailCounts = counts(row);
      [[row.recipient_count, 'Dépôts dans la plateforme'],
        [row.sender_id === userId || row.read_count !== null ? (emailCounts.SENT || 0) : '—', 'Acceptations par le serveur e-mail'],
        [row.read_count === null ? '—' : row.read_count, 'Lectures confirmées dans la plateforme']].forEach(([number, label]) => {
          const card = node('div'); card.append(node('strong', String(number)), node('span', label)); summaries.append(card);
        });
      const deliveries = $('[data-comm-recipients]'); deliveries.replaceChildren();
      (row.recipients || []).forEach(delivery => {
        const item = node('div', undefined, 'comm-recipient');
        item.append(node('strong', delivery.name), node('p', emailLabels[delivery.email_status] || 'État de l’e-mail indisponible'),
          node('p', delivery.read_at ? `Lu dans la plateforme le ${stamp(delivery.read_at)}` : 'Lecture non encore confirmée dans la plateforme'));
        if (delivery.email_sent_at) item.append(node('p', `Acceptation e-mail : ${stamp(delivery.email_sent_at)}`));
        if (delivery.email_error) item.append(node('p', delivery.email_error));
        if (delivery.email_history?.length) {
          const details = node('details'); details.append(node('summary', `${delivery.email_history.length} tentative(s) d’envoi e-mail`));
          delivery.email_history.forEach(attempt => details.append(node('p', `${attempt.number} · ${emailLabels[attempt.outcome] || attempt.outcome} · ${stamp(attempt.finished_at)}${attempt.error ? ' · ' + attempt.error : ''}`)));
          item.append(details);
        }
        deliveries.append(item);
      });
      $('[data-comm-mark-read]').hidden = !(row.recipients || []).some(item => item.user_id === userId && !item.read_at);
      $('[data-comm-retry]').hidden = !(row.sender_id === userId && emailCounts.FAILED);
      renderHistory();
    }
    async function openDetail(id) {
      try { state.selected = await request(`/api/v1/communications/${id}/`); renderDetail(); }
      catch (error) { notice(error.message, true); }
    }
    async function operation(button, action) {
      button.disabled = true;
      try { await action(); }
      catch (error) { notice(error.message, true); }
      finally { button.disabled = false; }
    }
    function newRequestKey() {
      if (window.crypto?.randomUUID) return window.crypto.randomUUID();
      const bytes = window.crypto.getRandomValues(new Uint8Array(16)); bytes[6] = (bytes[6] & 15) | 64; bytes[8] = (bytes[8] & 63) | 128;
      const hex = [...bytes].map(value => value.toString(16).padStart(2, '0')).join('');
      return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
    }
    async function attachmentForSend() {
      const mode = $('[data-comm-attachment-mode]').value;
      if (mode === 'none') return null;
      if (mode === 'local') {
        const file = $('[data-comm-file]').files[0];
        if (!file) throw new Error('Choisissez le fichier à joindre.');
        if (file.size > 10 * 1024 * 1024) throw new Error('La pièce jointe dépasse 10 Mo.');
        return file;
      }
      const value = $('[data-comm-existing]').value;
      if (!value) throw new Error('Choisissez un document accessible.');
      const [kind, id, revision] = value.split(':'); let url, filename;
      if (kind === 'dispatch') {
        const row = state.rows.find(item => String(item.id) === id);
        if (!row?.attachment) throw new Error('Ce document n’est plus disponible dans cette page. Actualisez l’historique.');
        url = row.attachment.download_url; filename = row.attachment.name;
      } else {
        const report = state.reports.find(item => String(item.id) === id);
        if (!report?.versions.some(item => String(item.number) === revision)) throw new Error('Cette version de rapport n’est plus disponible.');
        url = `/api/v1/st/reports/${id}/export/?revision=${revision}&file_format=pdf`;
        filename = `${report.reference}-v${revision}.pdf`;
      }
      const blob = await request(url, {}, true);
      if (blob.size > 10 * 1024 * 1024) throw new Error('Le document dépasse 10 Mo.');
      return new File([blob], filename, {type: blob.type});
    }
    async function submit(event) {
      event.preventDefault();
      if (!state.canSend || state.busy) return;
      if (!$('[data-comm-form]').reportValidity()) return;
      const target = state.targets.find(item => `${item.type}:${item.id}` === $('[data-comm-target]').value);
      if (!target?.sendable) { notice('Choisissez une cible disposant de membres confirmés.', true); return; }
      state.busy = true; $('[data-comm-fields]').disabled = true;
      const button = $('[data-comm-send]'); const original = button.textContent; button.textContent = 'Envoi en cours…';
      try {
        const upload = await attachmentForSend();
        if (!$('[data-comm-body]').value.trim() && !upload) throw new Error('Un message ou une pièce jointe est nécessaire.');
        const payload = new FormData();
        payload.set('subject', $('[data-comm-subject]').value.trim()); payload.set('body', $('[data-comm-body]').value.trim());
        payload.set(target.type === 'GT' ? 'gt_id' : 'sc_id', String(target.id));
        if (upload) payload.set('attachment', upload);
        state.requestKey ||= newRequestKey(); payload.set('request_key', state.requestKey);
        const dispatch = await request('/api/v1/communications/', {method: 'POST', body: payload});
        $('[data-comm-form]').reset(); $('[data-comm-existing-wrap]').hidden = true; $('[data-comm-file-wrap]').hidden = true;
        state.requestKey = null; state.offset = 0;
        state.selected = dispatch; renderDetail();
        notice(`Transmission enregistrée pour ${dispatch.recipient_count} membre(s). Le suivi des e-mails et des lectures est disponible ci-dessous.`);
        try { await loadHistory(); }
        catch (_) { notice(`Transmission enregistrée pour ${dispatch.recipient_count} membre(s). L’historique n’a pas pu être actualisé ; utilisez Actualiser avant de préparer un nouvel envoi.`, true); }
      } catch (error) { notice(error.message, true); }
      finally { state.busy = false; $('[data-comm-fields]').disabled = !state.canSend; button.textContent = original; }
    }
    async function initialize() {
      if (state.loading) return state.loading;
      state.loading = (async () => {
        try {
          await loadHistory();
          try {
            const data = await request('/api/v1/communications/targets/'); state.targets = data.results || []; populateTargets();
            try { state.reports = (await request('/api/v1/st/reports/')).results || []; populateDocuments(); }
            catch (_) { state.reports = []; populateDocuments(); }
          } catch (error) {
            state.canSend = false; $('[data-comm-fields]').disabled = true;
            $('[data-comm-access]').textContent = `Envoi indisponible : ${error.message}`;
            $('[data-comm-access]').classList.add('is-denied');
          }
          state.ready = true;
        } catch (error) {
          notice(error.message, true); $('[data-comm-list]').replaceChildren(node('p', 'L’historique n’a pas pu être chargé. Réessayez avec Actualiser.', 'comm-empty'));
        } finally { state.loading = null; }
      })();
      return state.loading;
    }
    $('[data-comm-form]').addEventListener('submit', submit);
    $('[data-comm-form]').addEventListener('input', () => { if (!state.busy) state.requestKey = null; });
    $('[data-comm-attachment-mode]').addEventListener('change', event => {
      $('[data-comm-existing-wrap]').hidden = event.target.value !== 'existing';
      $('[data-comm-file-wrap]').hidden = event.target.value !== 'local';
    });
    $('[data-comm-target]').addEventListener('change', () => {
      const target = state.targets.find(item => `${item.type}:${item.id}` === $('[data-comm-target]').value);
      $('[data-comm-target-hint]').textContent = target ? `${target.recipient_count} membre(s) confirmé(s) actuellement. Le périmètre est vérifié à l’envoi.` : 'Choisissez une SC ou un GT.';
    });
    $('[data-comm-search-form]').addEventListener('submit', event => { event.preventDefault(); state.offset = 0; operation($('[data-comm-search-form] button'), loadHistory); });
    $('[data-comm-direction]').addEventListener('change', () => { state.offset = 0; loadHistory().catch(error => notice(error.message, true)); });
    for (const selector of ['[data-comm-from]', '[data-comm-to]']) $(selector).addEventListener('change', () => { state.offset = 0; loadHistory().catch(error => notice(error.message, true)); });
    $('[data-comm-export]').addEventListener('click', () => {
      if (!state.rows.length) return;
      const columns = ['Date', 'Sens', 'Cible', 'Objet', 'Émetteur', 'Dépôts internes', 'Lectures confirmées', 'Échecs e-mail visibles', 'Source', 'Extraction'];
      const quote = value => {
        const valueText = String(value ?? '');
        const safe = /^[\s]*[=+@-]/.test(valueText) ? "'" + valueText : valueText;
        return `"${safe.replaceAll('"', '""')}"`;
      };
      const rows = state.rows.map(row => [row.created_at || '', row.sender_id === userId ? 'Envoyé' : 'Reçu', row.target.code,
        row.subject, row.sender_name, row.recipient_count, row.read_count ?? 'Non vérifiable', counts(row).FAILED || 0,
        'Transmissions accessibles au compte connecté', state.loadedAt?.toISOString() || '']);
      const csv = '\ufeff' + [columns, ...rows].map(row => row.map(quote).join(';')).join('\r\n');
      const url = URL.createObjectURL(new Blob([csv], {type: 'text/csv;charset=utf-8'}));
      const link = document.createElement('a'); link.href = url; link.download = 'transmissions-ctc-page-visible.csv'; link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
    $('[data-comm-refresh]').addEventListener('click', event => operation(event.currentTarget, initialize));
    $('[data-comm-previous]').addEventListener('click', () => { state.offset = Math.max(0, state.offset - 25); loadHistory().catch(error => notice(error.message, true)); });
    $('[data-comm-next]').addEventListener('click', () => { state.offset += 25; loadHistory().catch(error => notice(error.message, true)); });
    $('[data-comm-close]').addEventListener('click', () => { state.selected = null; $('[data-comm-detail]').hidden = true; renderHistory(); });
    $('[data-comm-mark-read]').addEventListener('click', event => operation(event.currentTarget, async () => {
      await request(`/api/v1/communications/${state.selected.id}/read/`, {method: 'POST'});
      await openDetail(state.selected.id); await loadHistory(); notice('Votre lecture est enregistrée.');
    }));
    $('[data-comm-retry]').addEventListener('click', event => operation(event.currentTarget, async () => {
      const data = await request(`/api/v1/communications/${state.selected.id}/retry-email/`, {method: 'POST'});
      await openDetail(state.selected.id); await loadHistory(); notice(`${data.recipients_requeued} e-mail(s) en échec remis en attente d’envoi.`);
    }));
    window.initCommunicationWorkspace = initialize;
    const panel = root.closest('.view-container');
    const visible = () => !panel || !panel.classList.contains('hidden');
    if (panel) new MutationObserver(() => { if (visible() && !state.ready) initialize(); }).observe(panel, {attributes: true, attributeFilter: ['class']});
    if (visible()) initialize();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount, {once: true});
  else mount();
})();
