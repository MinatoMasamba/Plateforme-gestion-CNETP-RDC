/* Ouverture intégrée : sept secondes visibles, puis barre pleine avant révélation. */
(function () {
    'use strict';
    const overlay = document.getElementById('workspace-splash-overlay');
    if (!overlay) return;
    const status = document.getElementById('workspace-splash-status');
    const percent = document.getElementById('workspace-splash-percent');
    document.documentElement.dataset.openingState = 'playing';
    let elapsed = 0, lastFrame = null;
    const duration = 7000;
    document.addEventListener('visibilitychange', () => { lastFrame = null; });
    function tick(now) {
        if (!document.hidden && lastFrame !== null) elapsed += now - lastFrame;
        lastFrame = now;
        const progress = Math.min(1, elapsed / duration);
        overlay.style.setProperty('--workspace-progress', String(progress));
        percent.textContent = `${Math.floor(progress * 100)} %`;
        if (progress < 1) {
            window.requestAnimationFrame(tick);
            return;
        }
        overlay.dataset.state = 'complete';
        document.documentElement.dataset.openingProgress = '100';
        document.documentElement.dataset.openingDurationMs = String(Math.round(elapsed));
        status.textContent = 'ESPACE DE TRAVAIL PRÊT';
        // Laisser peindre la barre à 100 %, puis la garder visible avant le fondu.
        window.requestAnimationFrame(() => window.setTimeout(() => {
            overlay.classList.add('is-hidden');
            window.setTimeout(() => {
                overlay.remove();
                document.documentElement.dataset.openingState = 'finished';
            }, 400);
        }, 250));
    }
    window.requestAnimationFrame(tick);
})();
