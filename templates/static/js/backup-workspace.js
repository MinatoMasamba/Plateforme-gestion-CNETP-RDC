(() => {
  'use strict';
  function mount(root) {
    if (root.dataset.mounted) return; root.dataset.mounted = 'true';
    const button = root.querySelector('[data-backup-run]'); const status = root.querySelector('[data-backup-status]');
    if (!button) return;
    button.addEventListener('click', async () => {
      const cookie = document.cookie.split('; ').find(value => value.startsWith('csrftoken='));
      button.disabled = true; status.textContent = 'Création et vérification de la sauvegarde en cours…'; status.dataset.error = 'false';
      try {
        const response = await fetch('/ctc/parametres/sauvegarde/', {method:'POST', credentials:'same-origin', headers:{'X-CSRFToken':cookie ? decodeURIComponent(cookie.slice(10)) : '', Accept:'application/json'}});
        const data = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(data.error || `Sauvegarde refusée (${response.status}).`);
        status.textContent = data.message || 'Sauvegarde et contrôles terminés.';
      } catch (error) { status.textContent = error.message || 'La sauvegarde a échoué.'; status.dataset.error = 'true'; }
      finally { button.disabled = false; }
    });
  }
  function mountAll() { document.querySelectorAll('[data-backup-workspace]').forEach(mount); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mountAll, {once:true}); else mountAll();
})();
