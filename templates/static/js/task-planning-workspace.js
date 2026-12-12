/* Plan de travail et livrables : lecture du workspace attribué par le serveur. */
(() => {
  'use strict';
  function mount(root) {
    if (!root || root.dataset.mounted) return;
    root.dataset.mounted = 'true';
    const $ = selector => root.querySelector(selector);
    const mode = root.dataset.mode;
    const state = {rows: [], loading: false};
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
      const values = [['Tâches attribuées', rows.length], ['En cours', rows.filter(row => row.assigned_task.status === 'IN_PROGRESS').length], ['Bloquées', rows.filter(row => row.assigned_task.status === 'BLOCKED').length], ['En retard', due]];
      values.forEach(([label, value]) => { const item = node('article', undefined, 'task-planning__metric'); item.append(node('strong', String(value))); item.append(node('span', label)); box.append(item); });
    }
    function render() {
      const box = $('[data-task-list]'); box.replaceChildren();
      const status = $('[data-task-status]').value; const query = $('[data-task-search]').value.trim().toLocaleLowerCase('fr');
      const today = new Date(); today.setHours(0,0,0,0);
      const horizon = new Date(today); horizon.setDate(horizon.getDate() + 7);
      const rows = state.rows.filter(row => {
        const task = row.assigned_task; const delivered = Boolean(row.required_output.reference || (row.required_output.review_status && row.required_output.review_status !== 'NOT_REQUIRED'));
        const due = task.due_date ? new Date(`${task.due_date}T00:00:00`) : null;
        const alert = due && task.status !== 'COMPLETED' && due <= horizon;
        return (mode !== 'deliverables' || delivered) && (mode !== 'alerts' || alert) && (status === 'all' || task.status === status)
          && `${task.title} ${row.norme?.reference_number || ''} ${row.required_output.reference || ''}`.toLocaleLowerCase('fr').includes(query);
      });
      if (!rows.length) { box.append(node('p', mode === 'deliverables' ? 'Aucun livrable officiellement attribué à votre compte.' : mode === 'alerts' ? 'Aucune échéance en retard ou prévue dans les sept prochains jours parmi vos tâches attribuées.' : 'Aucune tâche officiellement attribuée à votre compte.', 'task-planning__empty')); return; }
      rows.forEach(row => {
        const task = row.assigned_task; const card = node('article', undefined, 'task-planning__card');
        const head = node('header'); const titleWrap = node('div');
        titleWrap.append(node('h3', task.title));
        if (row.norme) titleWrap.append(node('span', `${row.norme.reference_number} · ${row.norme.title}`, 'task-planning__muted'));
        head.append(titleWrap);
        const badge = node('span', task.status_label, 'task-planning__badge'); badge.dataset.status = task.status; head.append(badge); card.append(head);
        if (task.description) card.append(node('p', task.description));
        const meta = node('div', undefined, 'task-planning__meta');
        meta.append(node('span', `Échéance : ${date(task.due_date)}`));
        meta.append(node('span', `Priorité : ${task.priority_label}`));
        meta.append(node('span', `Progression : ${task.progress}%`));
        if (row.required_output.reference) meta.append(node('span', `Livrable : ${row.required_output.reference}`));
        if (row.required_output.review_status_label) meta.append(node('span', `Revue : ${row.required_output.review_status_label}`));
        card.append(meta);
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
        renderSummary(state.rows); $('[data-task-filters]').hidden = false; render();
        notice(`${state.rows.length} tâche(s) attribuée(s) à votre compte. Les tâches d’autres responsables ne sont pas affichées.`);
      } catch (error) { notice(error.message || 'Impossible de charger le workspace.', true); $('[data-task-list]').replaceChildren(); }
      finally { state.loading = false; root.setAttribute('aria-busy', 'false'); }
    }
    $('[data-task-refresh]').addEventListener('click', load);
    $('[data-task-status]').addEventListener('change', render); $('[data-task-search]').addEventListener('input', render);
    load();
  }
  function mountAll() { document.querySelectorAll('[data-task-planning]').forEach(mount); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountAll, {once:true}); else mountAll();
})();
