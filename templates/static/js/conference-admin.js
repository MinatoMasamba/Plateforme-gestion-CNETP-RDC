(() => {
  'use strict';
  const pickers = [];
  const normalize = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase('fr');
  document.querySelectorAll('[data-picker]').forEach(root => {
    const select = root.querySelector('select'), ui = root.querySelector('.cf-picker-ui');
    if (!select || !ui) return;
    const trigger = ui.querySelector('.cf-picker-trigger'), panel = ui.querySelector('.cf-picker-panel');
    const search = panel.querySelector('input[type=search]'), results = panel.querySelector('.cf-picker-results');
    const chips = ui.querySelector('.cf-chips'), summary = ui.querySelector('[data-picker-summary]');
    const options = [...select.options];
    const picker = {select, close() { panel.hidden = true; trigger.setAttribute('aria-expanded', 'false'); }};
    pickers.push(picker);
    function render() {
      results.replaceChildren();
      const query = normalize(search.value);
      const visible = options.filter(option => normalize(option.text).includes(query));
      visible.forEach(option => {
        const label = document.createElement('label'); label.className = 'cf-person';
        const checkbox = document.createElement('input'); checkbox.type = 'checkbox'; checkbox.checked = option.selected;
        const text = document.createElement('span'); text.textContent = option.text;
        checkbox.addEventListener('change', () => { option.selected = checkbox.checked; refresh(); });
        label.append(checkbox, text); results.append(label);
      });
      if (!visible.length) { const empty = document.createElement('p'); empty.className = 'cf-section-note'; empty.textContent = 'Aucune personne ne correspond à la recherche.'; results.append(empty); }
      panel.querySelector('[data-result-count]').textContent = `${visible.length} résultat${visible.length > 1 ? 's' : ''}`;
    }
    function refresh() {
      const selected = options.filter(option => option.selected);
      summary.textContent = selected.length ? `${selected.length} personne${selected.length > 1 ? 's' : ''} sélectionnée${selected.length > 1 ? 's' : ''}` : 'Choisir des personnes';
      chips.replaceChildren();
      selected.forEach(option => {
        const chip = document.createElement('span'); chip.className = 'cf-chip';
        const name = document.createElement('span'); name.textContent = option.text; name.title = option.text;
        const remove = document.createElement('button'); remove.type = 'button'; remove.textContent = '×'; remove.setAttribute('aria-label', `Retirer ${option.text}`);
        remove.addEventListener('click', () => { option.selected = false; refresh(); render(); trigger.focus(); });
        chip.append(name, remove); chips.append(chip);
      });
      select.dispatchEvent(new Event('change', {bubbles: true}));
    }
    trigger.addEventListener('click', () => {
      const opening = panel.hidden; pickers.forEach(p => p.close());
      if (opening) { panel.hidden = false; trigger.setAttribute('aria-expanded', 'true'); render(); search.focus(); }
    });
    trigger.addEventListener('keydown', event => { if (event.key === 'ArrowDown') { event.preventDefault(); if (panel.hidden) trigger.click(); else search.focus(); } });
    panel.querySelector('[data-picker-done]').addEventListener('click', () => { picker.close(); trigger.focus(); });
    search.addEventListener('input', render);
    ui.addEventListener('keydown', event => { if (event.key === 'Escape') { picker.close(); trigger.focus(); } });
    document.addEventListener('click', event => { if (!root.contains(event.target)) picker.close(); });
    select.hidden = true; ui.hidden = false; refresh();
  });
  const tabs = [...document.querySelectorAll('[data-doc-tab]')];
  function activate(tab) {
    tabs.forEach(item => { const selected = item === tab; item.setAttribute('aria-selected', String(selected)); item.tabIndex = selected ? 0 : -1; document.getElementById(item.dataset.docTab).hidden = !selected; });
  }
  tabs.forEach((tab, index) => {
    tab.addEventListener('click', () => activate(tab));
    tab.addEventListener('keydown', event => {
      if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
      event.preventDefault(); const next = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1 : (index + (event.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
      activate(tabs[next]); tabs[next].focus();
    });
  });
  if (tabs.length) activate(document.querySelector('#id_documents')?.value.trim() ? tabs[1] : tabs[0]);
  const upload = document.querySelector('#id_fichiers'), fileList = document.querySelector('#cf-file-list');
  upload?.addEventListener('change', () => {
    fileList.replaceChildren();
    for (const file of upload.files) { const row = document.createElement('li'); row.textContent = `${file.name} · ${new Intl.NumberFormat('fr', {maximumFractionDigits: 1}).format(file.size / 1024 / 1024)} Mo`; fileList.append(row); }
    const invalid = upload.files.length > 10 || [...upload.files].some(file => file.size > 10 * 1024 * 1024);
    upload.setCustomValidity(invalid ? '10 fichiers maximum, de 10 Mo chacun au maximum.' : '');
    if (invalid) upload.reportValidity();
  });
})();
