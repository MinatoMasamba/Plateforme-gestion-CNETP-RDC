/* Le mode agrandi déplace le panneau courant et restitue le même contenu. */
window.ctcReading = (() => {
    'use strict';
    let dialog = null;
    const closers = new WeakMap();
    const normCard = document.querySelector('[data-ctc-norm-card]');
    const normFrame = normCard?.querySelector('[data-ctc-norm-frame]');
    const normBack = normCard?.querySelector('[data-ctc-norm-back]');
    const normStatus = normCard?.querySelector('[data-ctc-norm-status]');
    let normOrigin = null;

    function closeNorme(restoreFocus = true) {
        if (!normOrigin) return;
        const { view, scroller, scrollTop, link, drawer } = normOrigin;
        normOrigin = null;
        normCard.hidden = true;
        normFrame.hidden = true;
        normFrame.removeAttribute('src');
        view.hidden = false;
        if (restoreFocus) {
            if (drawer) drawer.hidden = false;
            scroller.scrollTop = scrollTop;
            link.focus({ preventScroll: true });
        }
    }

    function openNorme(link, url) {
        const view = document.querySelector('#main-viewport-content > .view-container:not(.hidden)');
        const scroller = view?.closest('#ctc-main');
        if (!normCard || !scroller) return false;
        closeAll();
        const drawer = link.closest('[data-expert-detail-drawer]');
        normOrigin = { view, scroller, scrollTop: scroller.scrollTop, link, drawer };
        if (drawer) drawer.hidden = true;
        view.hidden = true;
        normCard.hidden = false;
        normStatus.textContent = 'Chargement de la norme…';
        normStatus.hidden = false;
        url.searchParams.set('embedded', '1');
        normFrame.src = url.href;
        scroller.scrollTop = 0;
        normBack.focus({ preventScroll: true });
        return true;
    }

    normBack?.addEventListener('click', () => closeNorme());
    normCard?.addEventListener('keydown', event => {
        if (event.key === 'Escape') closeNorme();
    });
    normFrame?.addEventListener('load', () => {
        if (!normOrigin) return;
        const doc = normFrame.contentDocument;
        if (doc?.URL === 'about:blank') return;
        const ready = doc?.body?.hasAttribute('data-ctc-embedded-norm');
        normFrame.hidden = !ready;
        normStatus.hidden = Boolean(ready);
        if (!ready) {
            normStatus.textContent = 'Impossible de charger la norme. Revenez à la liste pour réessayer.';
            return;
        }
        doc.addEventListener('keydown', event => {
            if (event.key === 'Escape' && !event.defaultPrevented &&
                !event.target.closest('input, select, textarea, [contenteditable]')) closeNorme();
        });
    });

    function open(content, title, trigger, host = content.parentElement) {
        if (!host || content.contains(host)) return;
        const previous = dialog;
        const scroller = content.closest('.rx-reading__body, #ctc-main');
        const scrollTop = scroller?.scrollTop;
        const placeholder = content.isConnected ? document.createElement('div') : null;
        if (placeholder) {
            placeholder.setAttribute('aria-hidden', 'true');
            placeholder.style.height = content.getBoundingClientRect().height + 'px';
            content.before(placeholder);
        }

        const panel = document.createElement('dialog');
        panel.className = 'rx-reading';
        panel.setAttribute('aria-labelledby', 'rx-reading-title');
        panel.innerHTML = '<header class="rx-reading__toolbar"><h2 id="rx-reading-title"></h2><button type="button" class="rx-secondary">Fermer</button></header><div class="rx-reading__body"></div>';
        panel.querySelector('h2').textContent = content.dataset.rxTitle || title;
        const close = panel.querySelector('button');
        close.addEventListener('click', () => closePanel(panel));
        panel.querySelector('.rx-reading__body').append(content);
        host.append(panel);
        dialog = panel;
        const restore = () => {
            if (!closers.has(panel)) return;
            closers.delete(panel);
            if (placeholder?.isConnected) placeholder.replaceWith(content);
            panel.remove();
            dialog = previous;
            if (scroller?.isConnected) scroller.scrollTop = scrollTop;
            if (trigger instanceof HTMLElement && trigger.getClientRects().length) trigger.focus({ preventScroll: true });
        };
        closers.set(panel, restore);
        panel.addEventListener('close', restore, { once: true });
        panel.showModal();
        close.focus();
    }

    function closePanel(panel = dialog) {
        if (!panel) return;
        panel.close();
        closers.get(panel)?.();
    }

    function closeAll() {
        while (dialog) closePanel();
    }

    function attach(content, title) {
        if (!content || content.dataset.rxZoomBound) return;
        content.dataset.rxZoom = title;
        content.dataset.rxZoomBound = 'true';
        const controls = document.createElement('div');
        controls.className = 'rx-zoom-controls';
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'rx-secondary';
        button.textContent = 'Agrandir';
        button.setAttribute('aria-label', 'Agrandir · ' + title);
        button.addEventListener('click', () => open(content, title, button));
        controls.append(button);
        const heading = content.querySelector(':scope > header, :scope > .rx-registry-heading');
        if (heading) heading.append(controls);
        else content.prepend(controls);
    }

    document.addEventListener('dblclick', event => {
        if (dialog || event.target.closest('a, button, input, select, summary, label, [contenteditable]')) return;
        const content = event.target.closest('[data-rx-zoom-bound]');
        if (content) {
            const trigger = content.querySelector('.rx-zoom-controls button');
            if (trigger) open(content, content.dataset.rxZoom, trigger);
        }
    });

    document.addEventListener('click', event => {
        if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        const link = event.target.closest('a[href]') ||
            event.target.closest('tr[data-ctc-norm-row]')?.querySelector('[data-ctc-norm-link]');
        if (!link || (link.closest('tr[data-ctc-norm-row]') &&
            event.target.closest('button, input, select, label, summary'))) return;
        const url = new URL(link.href);
        if (url.origin === location.origin && /^\/ctc\/norme\/\d+\/lecture\/$/.test(url.pathname) && openNorme(link, url)) {
            event.preventDefault();
            event.stopPropagation();
        }
    }, true);

    document.addEventListener('click', event => {
        const link = event.target.closest('a[data-rx-document]');
        if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        const url = new URL(link.href);
        if (url.origin !== location.origin) return;
        event.preventDefault();
        const viewer = document.createElement('section');
        viewer.className = 'rx-document-viewer';
        const direct = link.cloneNode(true);
        direct.removeAttribute('data-rx-document');
        direct.textContent = link.dataset.rxPreview === 'receipt' ? 'Ouvrir le PDF dans un onglet' : 'Ouvrir le fichier dans un onglet';
        direct.className = 'rx-secondary';
        const frame = document.createElement('iframe');
        frame.title = link.dataset.rxDocument;
        if (link.dataset.rxPreview === 'receipt') url.searchParams.set('preview', '1');
        frame.src = url;
        viewer.append(direct, frame);
        open(viewer, link.dataset.rxDocument, link, link.closest('dialog[open], .rx-workspace'));
    });

    document.addEventListener('DOMContentLoaded', () => {
        document.querySelectorAll('[data-rx-zoom]').forEach(content => attach(content, content.dataset.rxZoom));
        if (!['ST-V3-06', 'ST-V3-07'].includes(window.CTC_CTX?.st_post_code)) return;
        const views = {
            assignations: 'Mes travaux',
            ctc_requests: 'Demandes à traiter',
            dossiers: 'Dossiers normatifs',
            experts: 'Annuaire des experts',
            rapports: 'Rapports de travail',
            reunions: 'Réunions et convocations',
            matrice_st: 'Organisation du ST',
            tracabilite: 'Traçabilité',
        };
        for (const [id, title] of Object.entries(views)) {
            const view = document.getElementById('view-' + id);
            if (!view || view.querySelector('[data-rx-zoom-bound]')) continue;
            const sections = [...view.children].filter(child => !child.matches('script, style'));
            if (!sections.length) continue;
            const wrapper = document.createElement('div');
            sections[0].before(wrapper);
            wrapper.append(...sections);
            attach(wrapper, title);
        }
    });

    return { open, attach, closeAll, closeNorme, current: () => dialog };
})();
