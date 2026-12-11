(() => {
  'use strict';
  function matches(assignments, scs, groups) {
    if (!scs.length && !groups.length) return true;
    return assignments.some(row => (!scs.length || scs.includes(row.sc)) && (!groups.length || groups.includes(row.wg)));
  }
  const rootWindow = typeof window === 'undefined' ? globalThis : window;
  rootWindow.CnetpConferenceScope = {matches};
  if (typeof document === 'undefined') return;
  const scope = JSON.parse(document.getElementById('cf-scope-data')?.textContent || '{"groups":{},"members":{}}');
  const selectedValues = name => [...(document.querySelector(`select[name="${name}"]`)?.selectedOptions || [])].map(option => option.value);
  const visibleOption = (name, option) => {
    const scs = selectedValues('sous_commissions'), groups = selectedValues('groupes_travail');
    if (name === 'sous_commissions') return true;
    if (name === 'groupes_travail') return !scs.length || scs.includes(scope.groups[option.value]);
    return matches(scope.members[option.value] || [], scs, groups);
  };
  const pickers = [];
  const normalize = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase('fr');
  document.querySelectorAll('[data-picker]').forEach(root => {
    const select = root.querySelector('select'), ui = root.querySelector('.cf-picker-ui');
    if (!select || !ui) return;
    const trigger = ui.querySelector('.cf-picker-trigger'), panel = ui.querySelector('.cf-picker-panel');
    const search = panel.querySelector('input[type=search]'), results = panel.querySelector('.cf-picker-results');
    const chips = ui.querySelector('.cf-chips'), summary = ui.querySelector('[data-picker-summary]');
    const options = [...select.options];
    const labels = select.name === 'sous_commissions' ? {one:'SC',many:'SC',choose:'Toutes les sous-commissions'}
      : select.name === 'groupes_travail' ? {one:'groupe',many:'groupes',choose:'Tous les groupes de travail'}
      : {one:'personne',many:'personnes',choose:'Choisir des personnes'};
    const picker = {select, options, render, refresh, close() { panel.hidden = true; trigger.setAttribute('aria-expanded', 'false'); }};
    pickers.push(picker);
    function render() {
      results.replaceChildren();
      const query = normalize(search.value);
      const visible = options.filter(option => visibleOption(select.name, option) && normalize(option.text).includes(query));
      visible.forEach(option => {
        const label = document.createElement('label'); label.className = 'cf-person';
        const checkbox = document.createElement('input'); checkbox.type = 'checkbox'; checkbox.checked = option.selected;
        const text = document.createElement('span'); text.textContent = option.text;
        checkbox.addEventListener('change', () => { option.selected = checkbox.checked; refresh(); });
        label.append(checkbox, text); results.append(label);
      });
      if (!visible.length) { const empty = document.createElement('p'); empty.className = 'cf-section-note'; empty.textContent = 'Aucun résultat pour ces filtres et cette recherche.'; results.append(empty); }
      panel.querySelector('[data-result-count]').textContent = `${visible.length} résultat${visible.length > 1 ? 's' : ''}`;
    }
    function refresh(notify = true) {
      const selected = options.filter(option => option.selected);
      summary.textContent = selected.length ? `${selected.length} ${selected.length > 1 ? labels.many : labels.one} sélectionné${['personne','SC'].includes(labels.one) ? 'e' : ''}${selected.length > 1 ? 's' : ''}` : labels.choose;
      chips.replaceChildren();
      selected.forEach(option => {
        const chip = document.createElement('span'); chip.className = 'cf-chip';
        const name = document.createElement('span'); name.textContent = option.text; name.title = option.text;
        const remove = document.createElement('button'); remove.type = 'button'; remove.textContent = '×'; remove.setAttribute('aria-label', `Retirer ${option.text}`);
        remove.addEventListener('click', () => { option.selected = false; refresh(); render(); trigger.focus(); });
        chip.append(name, remove); chips.append(chip);
      });
      if (notify) select.dispatchEvent(new Event('change', {bubbles: true}));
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
  function updateFilters(event) {
    const scs = selectedValues('sous_commissions');
    const groupPicker = pickers.find(picker => picker.select.name === 'groupes_travail');
    if (groupPicker && scs.length) {
      groupPicker.options.forEach(option => { if (!scs.includes(scope.groups[option.value])) option.selected = false; });
      groupPicker.refresh(false);
    }
    pickers.forEach(picker => { if (picker.select !== event?.target) picker.render(); });
    const expertPicker = pickers.find(picker => picker.select.name === 'experts');
    const count = expertPicker?.options.filter(option => visibleOption('experts', option)).length || 0;
    const status = document.getElementById('cf-filter-status');
    if (status) status.textContent = `${count} expert${count === 1 ? '' : 's'} disponible${count === 1 ? '' : 's'} avec ces filtres. Les invités déjà choisis sont conservés.`;
  }
  for (const name of ['sous_commissions', 'groupes_travail']) document.querySelector(`select[name="${name}"]`)?.addEventListener('change', updateFilters);
  document.getElementById('cf-clear-filters')?.addEventListener('click', () => {
    pickers.filter(picker => ['sous_commissions', 'groupes_travail'].includes(picker.select.name)).forEach(picker => {
      picker.options.forEach(option => { option.selected = false; }); picker.refresh(false);
    });
    updateFilters();
  });
  updateFilters();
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
