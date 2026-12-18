/* Mesure de lecture du lecteur CTC : durée serveur, onglet visible et actif. */
(() => {
  'use strict';
  const normId = document.body.dataset.normReadId;
  if (!normId || !window.fetch || !window.crypto?.randomUUID) return;
  const visitId = window.crypto.randomUUID();
  const csrf = document.querySelector('meta[name="csrf-token"]')?.content || '';
  const status = document.querySelector('[data-norm-read-self]');
  const isActive = () => {
    if (document.visibilityState !== 'visible') return false;
    try {
      if (window.frameElement) {
        return !window.frameElement.hidden && !window.frameElement.closest('[hidden]') &&
          window.parent.document.visibilityState === 'visible' && (document.hasFocus() || window.parent.document.hasFocus());
      }
    } catch (_) { return false; }
    return document.hasFocus();
  };
  let pending = false;
  async function pulse(forceInactive = false) {
    if (pending && !forceInactive) return;
    pending = true;
    try {
      const response = await fetch(location.pathname, {
        method: 'POST', credentials: 'same-origin', keepalive: true,
        headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf},
        body: JSON.stringify({visit_id: visitId, visible: !forceInactive && isActive()}),
      });
      if (response.ok && status) {
        const result = await response.json();
        status.textContent = result.read
          ? 'Votre lecture de 60 secondes est enregistrée. Actualisez pour voir la liste mise à jour.'
          : `${result.active_seconds} seconde(s) de consultation active mesurée(s) pour cette ouverture.`;
      }
    } catch (_) { /* Une absence de réponse ne prouve aucune lecture. */ }
    finally { pending = false; }
  }
  pulse();
  const timer = setInterval(() => pulse(), 15000);
  document.addEventListener('visibilitychange', () => pulse(document.visibilityState !== 'visible'));
  window.addEventListener('blur', () => pulse(true));
  window.addEventListener('focus', () => pulse());
  window.addEventListener('pagehide', () => { clearInterval(timer); pulse(true); });
})();
