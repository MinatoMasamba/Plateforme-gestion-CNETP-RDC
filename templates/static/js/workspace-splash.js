/* Ouverture intégrée : sept secondes visibles, puis barre pleine avant révélation. */
(function () {
    'use strict';
    const overlay = document.getElementById('workspace-splash-overlay');
    if (!overlay) return;
    const status = document.getElementById('workspace-splash-status');
    const percent = document.getElementById('workspace-splash-percent');
    document.documentElement.dataset.openingState = 'playing';
    let elapsed = 0, lastFrame = null, complete = false;
    const duration = 7000;
    document.addEventListener('visibilitychange', () => { lastFrame = null; });
    function finish(force) {
        if (complete) return;
        complete = true;
        overlay.style.setProperty('--workspace-progress', '1');
        if (percent) percent.textContent = '100 %';
        if (status) status.textContent = 'ESPACE DE TRAVAIL PRÊT';
        overlay.dataset.state = 'complete';
        document.documentElement.dataset.openingProgress = '100';
        document.documentElement.dataset.openingDurationMs = String(Math.round(elapsed));
        const reveal = () => window.setTimeout(() => {
            overlay.classList.add('is-hidden');
            window.setTimeout(() => {
                overlay.remove();
                document.documentElement.dataset.openingState = 'finished';
            }, 400);
        }, 250);
        if (force) reveal();
        else window.requestAnimationFrame(reveal);
    }
    // Le splash est décoratif : il ne doit jamais bloquer l’application si les
    // images d’animation sont suspendues ou si l’onglet est resté en arrière-plan.
    window.setTimeout(() => finish(true), 10000);
    function tick(now) {
        if (complete) return;
        if (!document.hidden && lastFrame !== null) elapsed += now - lastFrame;
        lastFrame = now;
        const progress = Math.min(1, elapsed / duration);
        overlay.style.setProperty('--workspace-progress', String(progress));
        if (percent) percent.textContent = `${Math.floor(progress * 100)} %`;
        if (progress < 1) {
            window.requestAnimationFrame(tick);
            return;
        }
        // Laisser peindre la barre à 100 %, puis la garder visible avant le fondu.
        finish(false);
    }
    window.requestAnimationFrame(tick);
})();
