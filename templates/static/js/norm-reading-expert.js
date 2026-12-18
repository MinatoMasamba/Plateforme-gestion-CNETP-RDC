/* Lecture mesurée dans le lecteur de l'espace expert. */
window.normReadingExpert = (() => {
  'use strict';
  let current = null;
  function stop() {
    if (!current) return;
    const state = current; current = null;
    clearInterval(state.timer);
    state.pulse(true);
    document.removeEventListener('visibilitychange', state.onVisibility);
    window.removeEventListener('blur', state.onBlur);
    window.removeEventListener('focus', state.onFocus);
  }
  function start(normId, onRead) {
    stop();
    if (!normId || !window.crypto?.randomUUID) return;
    const visitId = window.crypto.randomUUID();
    const status = document.getElementById('norm-reader-reading-status');
    const csrf = document.querySelector('meta[name="csrf-token"]')?.content || '';
    const endpoint = `/api/v1/norms/${encodeURIComponent(normId)}/reading/`;
    let pending = false;
    let wasRead = false;
    const active = () => document.visibilityState === 'visible' && document.hasFocus() &&
      document.getElementById('module-norm-reader')?.classList.contains('active');
    async function pulse(forceInactive = false) {
      if (pending && !forceInactive) return;
      pending = true;
      try {
        const response = await fetch(endpoint, {method: 'POST', credentials: 'same-origin', keepalive: true,
          headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf},
          body: JSON.stringify({visit_id: visitId, visible: !forceInactive && active()})});
        if (response.ok && current?.visitId === visitId) {
          const result = await response.json();
          if (status) status.textContent = result.read
            ? 'Votre lecture de 60 secondes est enregistrée.'
            : `${result.active_seconds} seconde(s) de consultation active mesurée(s).`;
          if (result.read && !wasRead) { wasRead = true; onRead?.(); }
        }
      } catch (_) { if (status) status.textContent = 'Mesure de lecture momentanément indisponible.'; }
      finally { pending = false; }
    }
    const onVisibility = () => pulse(document.visibilityState !== 'visible');
    const onBlur = () => pulse(true);
    const onFocus = () => pulse();
    document.addEventListener('visibilitychange', onVisibility);
    window.addEventListener('blur', onBlur);
    window.addEventListener('focus', onFocus);
    const timer = setInterval(() => pulse(), 15000);
    current = {visitId, timer, pulse, onVisibility, onBlur, onFocus};
    pulse();
  }
  return {start, stop};
})();
