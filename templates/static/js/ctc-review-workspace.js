(() => {
  'use strict';
  const root = document.querySelector('[data-ctc-review]');
  const data = document.getElementById('ctc-review-data');
  if (!root || !data) return;
  const config = JSON.parse(data.textContent);
  const form = root.querySelector('[data-review-form]');
  const result = root.querySelector('[data-review-result]');
  const reload = root.querySelector('[data-review-reload]');
  const flatten = value => typeof value === 'string' ? value : Array.isArray(value) ? value.map(flatten).join(' · ') : value && typeof value === 'object' ? Object.values(value).map(flatten).join(' · ') : '';
  reload.addEventListener('click', () => window.location.reload());
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (!config.can_decide || form.dataset.busy) return;
    const decision = event.submitter?.value;
    if (!['APPROVED', 'REJECTED'].includes(decision)) return;
    const notes = form.elements.notes.value.trim();
    if (!notes) { form.elements.notes.focus(); return; }
    const buttons = [...form.querySelectorAll('button')];
    const token = form.querySelector('[name=csrfmiddlewaretoken]').value;
    const url = decision === 'REJECTED' ? config.reject_url : config.url;
    const headers = {'X-CSRFToken': token};
    let body;
    if (config.kind === 'legal') {
      headers['Content-Type'] = 'application/json'; body = JSON.stringify({comments: notes});
    } else {
      body = new URLSearchParams({status: decision, notes, feedback: notes});
      if (form.elements.iso_references) body.set('iso_references', form.elements.iso_references.value.trim());
    }
    form.dataset.busy = 'true'; buttons.forEach(button => { button.disabled = true; });
    result.hidden = false; result.setAttribute('role', 'status'); result.textContent = 'Enregistrement de votre avis…';
    try {
      const response = await fetch(url, {method: 'POST', credentials: 'same-origin', headers, body});
      const payload = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(flatten(payload.error || payload.detail || payload) || `Décision refusée (${response.status}).`);
      result.textContent = decision === 'APPROVED' ? 'Avis accepté et enregistré. Vous pouvez relire le résultat.' : 'Avis défavorable enregistré. Le dossier ne peut pas avancer sur la base d’un accord pour cet examen.';
      form.querySelector('fieldset').disabled = true; config.can_decide = false; reload.hidden = false;
    } catch (error) {
      result.setAttribute('role', 'alert'); result.textContent = error.message;
      buttons.forEach(button => { button.disabled = false; });
    } finally { delete form.dataset.busy; }
  });
})();
