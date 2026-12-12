(() => {
  'use strict';
  function mount(root) {
    if (root.dataset.mounted || root.dataset.authorized !== 'true') return;
    root.dataset.mounted = 'true';
    const status = root.querySelector('[data-contributions-status]');
    const values = root.querySelector('[data-contributions-values]');
    const button = root.querySelector('[data-contributions-refresh]');
    const item = (title, value, note) => {
      const card = document.createElement('article'); card.className = 'task-planning__metric';
      const heading = document.createElement('span'); heading.textContent = title;
      const amount = document.createElement('strong'); amount.textContent = value;
      const detail = document.createElement('span'); detail.textContent = note;
      card.append(heading, amount, detail); return card;
    };
    async function load() {
      button.disabled = true; status.textContent = 'Chargement des agrégats historiques…'; values.replaceChildren();
      try {
        const response = await fetch('/api/v1/st/records/finance-summary/', {credentials:'same-origin', headers:{Accept:'application/json'}});
        const data = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : `Consultation refusée (${response.status}).`);
        const legacy = data.legacy || {};
        values.append(item('Cotisations attendues', `${legacy.cotisations_expected ?? '—'}`, 'Devise historique non unifiée'));
        values.append(item('Paiements confirmés', `${legacy.cotisations_confirmed ?? '—'}`, 'Montant agrégé par le service serveur'));
        values.append(item('Jetons en attente', `${legacy.jetons_pending ?? '—'}`, 'Montant agrégé par le service serveur'));
        values.append(item('Jetons payés', `${legacy.jetons_paid ?? '—'}`, 'Montant agrégé par le service serveur'));
        status.textContent = 'Données historiques agrégées. Elles ne constituent pas un état financier officiel.';
      } catch (error) { status.textContent = error.message || 'Données indisponibles.'; status.dataset.error = 'true'; }
      finally { button.disabled = false; }
    }
    button.addEventListener('click', load); load();
  }
  function mountAll() { document.querySelectorAll('[data-contributions]').forEach(mount); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountAll, {once:true}); else mountAll();
})();
