(() => {
    'use strict';
    const root = document.getElementById('ctc-statistics');
    if (!root) return;

    const chart = root.querySelector('[data-sc-chart]');
    const rows = [...chart.querySelectorAll('[data-sc-chart-row]')];
    const description = chart.querySelector('[data-sc-metric-description]');
    const scale = chart.querySelector('[data-sc-chart-scale]');
    const measures = {
        norms: { label: 'Normes', description: 'Normes rattachées aux groupes de travail de chaque SC.' },
        tasks: { label: 'Tâches', description: 'Tâches rattachées à la SC ou à ses groupes.' },
        overdue: { label: 'Retards', description: 'Tâches non terminées dont l’échéance est dépassée.' },
        progress: { label: 'Avancement', description: 'Progression pondérée des tâches par sous-commission.' },
    };
    const format = new Intl.NumberFormat('fr');
    const panels = new Map([...root.querySelectorAll('[data-ctc-stat-panel]')].map(panel => [panel.dataset.ctcStatPanel, panel]));
    const origins = new Map();

    function renderMetric(key) {
        const metric = measures[key];
        const ceiling = key === 'progress' ? 100 : Math.max(0, ...rows.map(row => Number(row.dataset[key])));
        description.textContent = metric.description;
        chart.dataset.measure = key;
        scale.textContent = ceiling
            ? 'Échelle commune : de 0 à ' + format.format(ceiling) + (key === 'progress' ? ' %.' : '.')
            : 'Aucun résultat pour cette mesure.';
        for (const row of rows) {
            const value = row.dataset[key];
            const meter = row.querySelector('meter');
            meter.hidden = value === '';
            meter.max = ceiling || 1;
            meter.value = Number(value) || 0;
            row.querySelector('[data-sc-value]').textContent = value === '' ? 'Non mesuré' : format.format(Number(value)) + (key === 'progress' ? ' %' : '');
        }
    }

    chart.addEventListener('change', event => {
        if (event.target.name === 'sc-chart-metric') renderMetric(event.target.value);
    });
    renderMetric(chart.querySelector('input:checked').value);

    root.addEventListener('click', event => {
        const button = event.target.closest('[data-ctc-stat-target]');
        if (!button || !root.contains(button)) return;
        const target = button.dataset.ctcStatTarget;
        const panel = panels.get(target);
        if (!panel) return;
        window.ctcReading?.closeAll();
        const current = button.closest('[data-ctc-stat-panel]');
        if (current && !button.hasAttribute('data-ctc-stat-back')) origins.set(current.dataset.ctcStatPanel, button);
        panels.forEach(item => item.classList.toggle('hidden', item !== panel));
        const origin = button.hasAttribute('data-ctc-stat-back') ? origins.get(target) : null;
        const heading = origin?.getClientRects().length ? origin : panel.querySelector('h3, h4') || panel;
        if (!heading.matches('button, a')) heading.tabIndex = -1;
        heading.focus({ preventScroll: true });
        heading.scrollIntoView({ block: 'nearest' });
    });
})();
