/* Plan de travail et livrables : lecture du workspace attribué par le serveur. */
(() => {
  'use strict';
  function mount(root) {
    if (!root || root.dataset.mounted) return;
    root.dataset.mounted = 'true';
    const $ = selector => root.querySelector(selector);
    const mode = root.dataset.mode;
    const state = {rows: [], loading: false, visibleRows: [], loadedAt: null};
    const node = (tag, text, className) => { const el = document.createElement(tag); if (text !== undefined) el.textContent = text; if (className) el.className = className; return el; };
    const date = value => {
      if (!value) return 'Aucune échéance définie';
      const parsed = new Date(`${value}T00:00:00`);
      return Number.isNaN(parsed.getTime()) ? 'Échéance indisponible' : parsed.toLocaleDateString('fr-FR', {dateStyle:'medium'});
    };
    function notice(message, error = false) { const box = $('[data-task-notice]'); box.textContent = message; box.hidden = !message; box.dataset.error = error ? 'true' : 'false'; box.setAttribute('role', error ? 'alert' : 'status'); }
    function renderSummary(rows) {
      const box = $('[data-task-summary]'); box.replaceChildren();
      const today = new Date(); today.setHours(0,0,0,0);
      const due = rows.filter(row => row.assigned_task.due_date && new Date(`${row.assigned_task.due_date}T00:00:00`) < today && row.assigned_task.status !== 'COMPLETED').length;
      const label = mode === 'deliverables' ? 'Livrables' : mode === 'alerts' ? 'Échéances' : 'Tâches';
      const values = [[label, rows.length], ['Terminées', rows.filter(row => row.assigned_task.status === 'COMPLETED').length], ['Bloquées', rows.filter(row => row.assigned_task.status === 'BLOCKED').length], ['En retard', due]];
      values.forEach(([label, value]) => { const item = node('article', undefined, 'task-planning__metric'); item.append(node('strong', String(value))); item.append(node('span', label)); box.append(item); });
    }
    function render() {
      const box = $('[data-task-list]'); box.replaceChildren();
      const status = $('[data-task-status]').value; const query = $('[data-task-search]').value.trim().toLocaleLowerCase('fr');
      const from = $('[data-task-from]').value;
      const to = $('[data-task-to]').value;
      const today = new Date(); today.setHours(0,0,0,0);
      const horizon = new Date(today); horizon.setDate(horizon.getDate() + 7);
      const scopedRows = state.rows.filter(row => {
        const task = row.assigned_task; const delivered = Boolean(row.required_output.reference || (row.required_output.review_status && row.required_output.review_status !== 'NOT_REQUIRED'));
        const due = task.due_date ? new Date(`${task.due_date}T00:00:00`) : null;
        const alert = due && task.status !== 'COMPLETED' && due <= horizon;
        return (mode !== 'deliverables' || delivered) && (mode !== 'alerts' || alert);
      });
      const rows = scopedRows.filter(row =>
        (status === 'all' || row.assigned_task.status === status) &&
        (!from || row.assigned_task.due_date && row.assigned_task.due_date >= from) &&
        (!to || row.assigned_task.due_date && row.assigned_task.due_date <= to) &&
        `${row.assigned_task.title} ${row.norme?.reference_number || ''} ${row.required_output.reference || ''}`.toLocaleLowerCase('fr').includes(query)
      );
      state.visibleRows = rows;
      $('[data-task-export]').disabled = rows.length === 0;
      renderSummary(rows);
      if (!rows.length && (query || status !== 'all' || from || to)) {
        const empty = node('div', undefined, 'task-planning__empty');
        empty.append(node('p', 'Aucun résultat pour ces filtres.'));
        const reset = node('button', 'Effacer les filtres', 'institutional-secondary');
        reset.type = 'button';
        reset.addEventListener('click', () => {
          $('[data-task-status]').value = 'all';
          $('[data-task-search]').value = '';
          $('[data-task-from]').value = '';
          $('[data-task-to]').value = '';
          render();
          $('[data-task-search]').focus();
        });
        empty.append(reset);
        box.append(empty);
        return;
      }
      if (!rows.length) { box.append(node('p', mode === 'deliverables' ? 'Aucun livrable officiellement attribué à votre compte.' : mode === 'alerts' ? 'Aucune échéance en retard ou prévue dans les sept prochains jours parmi vos tâches attribuées.' : 'Aucune tâche officiellement attribuée à votre compte.', 'task-planning__empty')); return; }
      rows.forEach(row => {
        const task = row.assigned_task; const card = node('article', undefined, 'task-planning__card');
        const head = node('header'); const titleWrap = node('div');
        titleWrap.append(node('h3', task.title));
        if (row.norme) titleWrap.append(node('span', `${row.norme.reference_number} · ${row.norme.title}`, 'task-planning__muted'));
        head.append(titleWrap);
        const badge = node('span', task.status_label, 'task-planning__badge'); badge.dataset.status = task.status; head.append(badge); card.append(head);
        const meta = node('div', undefined, 'task-planning__meta');
        const overdue = task.due_date && new Date(`${task.due_date}T00:00:00`) < today && task.status !== 'COMPLETED';
        const due = node('span', `${overdue ? 'En retard' : 'Échéance'} : ${date(task.due_date)}`);
        if (overdue) due.classList.add('task-planning__overdue');
        meta.append(due);
        meta.append(node('span', `Priorité : ${task.priority_label}`));
        meta.append(node('span', `Progression enregistrée : ${task.progress}%`));
        if (row.required_output.reference) meta.append(node('span', `Livrable : ${row.required_output.reference}`));
        if (row.required_output.review_status_label) meta.append(node('span', `Revue : ${row.required_output.review_status_label}`));
        card.append(meta);
        if (row.history?.length) {
          const history = node('details', undefined, 'task-planning__history');
          history.append(node('summary', `Historique · ${row.history.length} opération(s)`));
          const list = node('ul');
          row.history.forEach(entry => {
            const item = node('li');
            const at = entry.at ? new Date(entry.at) : null;
            const timestamp = at && !Number.isNaN(at.getTime()) ? at.toLocaleString('fr-FR', {dateStyle: 'short', timeStyle: 'short'}) : 'Date non renseignée';
            item.append(node('time', timestamp));
            item.append(node('strong', entry.title || entry.type || 'Opération'));
            if (entry.detail) item.append(node('span', entry.detail));
            list.append(item);
          });
          history.append(list);
          card.append(history);
        }
        if (task.description) {
          card.append(node('p', task.description, 'task-planning__description'));
          if (root.hasAttribute('data-task-reading')) window.ctcReading?.attach(card, task.title);
        }
        if (row.norme) { const link = node('a', 'Ouvrir le dossier normatif', 'task-planning__link'); link.href = `/ctc/norme/${encodeURIComponent(row.norme.id)}/`; card.append(link); }
        box.append(card);
      });
    }
    async function load() {
      if (state.loading) return; state.loading = true; root.setAttribute('aria-busy', 'true'); notice('Chargement des tâches officiellement attribuées…');
      try {
        const response = await (window.fetchWithTimeout || window.fetch.bind(window))('/api/v1/tasks/workspace/', {credentials:'same-origin', headers:{Accept:'application/json'}});
        if (!response.ok) throw new Error(response.status === 403 ? 'Votre compte actif ne dispose pas de tâches autorisées dans ce workspace.' : `Chargement indisponible (${response.status}).`);
        const payload = await response.json(); state.rows = Array.isArray(payload.tasks) ? payload.tasks : [];
        state.loadedAt = new Date();
        const source = $('[data-task-source]');
        source.textContent = `Source : tâches officiellement attribuées à votre compte · Actualisé le ${state.loadedAt.toLocaleString('fr-FR', {dateStyle: 'medium', timeStyle: 'short'})}. Les périodes filtrent les échéances.`;
        source.hidden = false;
        $('[data-task-filters]').hidden = false;
        render();
        notice('');
      } catch (error) {
        state.rows = [];
        state.loadedAt = null;
        $('[data-task-filters]').hidden = true;
        $('[data-task-source]').hidden = true;
        $('[data-task-summary]').replaceChildren();
        $('[data-task-list]').replaceChildren();
        notice(error.message || 'Impossible de charger les tâches.', true);
      }
      finally { state.loading = false; root.setAttribute('aria-busy', 'false'); }
    }
    $('[data-task-refresh]').addEventListener('click', load);
    $('[data-task-status]').addEventListener('change', render); $('[data-task-search]').addEventListener('input', render);
    $('[data-task-from]').addEventListener('change', render);
    $('[data-task-to]').addEventListener('change', render);
    $('[data-task-export]').addEventListener('click', () => {
      const columns = ['Référence', 'Tâche', 'État', 'Échéance', 'Priorité', 'Progression enregistrée', 'Livrable', 'Revue', 'Source', 'Extraction'];
      const quote = value => {
        const text = String(value ?? '');
        const safe = /^[\s]*[=+@-]/.test(text) ? "'" + text : text;
        return `"${safe.replaceAll('"', '""')}"`;
      };
      const rows = state.visibleRows.map(row => {
        const task = row.assigned_task;
        return [row.norme?.reference_number || '', task.title, task.status_label, task.due_date || '',
          task.priority_label, task.progress, row.required_output.reference || '', row.required_output.review_status_label || '',
          'Tâches attribuées au compte connecté', state.loadedAt?.toISOString() || ''];
      });
      const csv = '\ufeff' + [columns, ...rows].map(row => row.map(quote).join(';')).join('\r\n');
      const url = URL.createObjectURL(new Blob([csv], {type: 'text/csv;charset=utf-8'}));
      const link = document.createElement('a');
      link.href = url;
      link.download = 'taches-ctc-visibles.csv';
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
    load();
  }
  function mountAll() { document.querySelectorAll('[data-task-planning]').forEach(mount); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountAll, {once:true}); else mountAll();
})();
