(function () {
    'use strict';

    const safeText = value => String(value ?? '').replace(/[&<>"']/g, character => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    })[character]);

    window.openWGNormInEditor = async function (normId) {
        if (!normId) return;
        const state = window.sidebarState;
        if (state) state.selectedDocId = String(normId);
        if (typeof window.loadModule === 'function') await window.loadModule('editor');
        if (typeof window.loadDocumentDetails === 'function') await window.loadDocumentDetails(normId);
    };

    function ensureNewNormButton() {
        const count = document.getElementById('wg-norms-count');
        const header = count?.parentElement;
        if (!header || header.querySelector('[data-wg-new-norm]')) return;
        header.classList.add('items-center', 'gap-2', 'flex-wrap');
        const button = document.createElement('button');
        button.type = 'button';
        button.dataset.wgNewNorm = '';
        button.className = 'inline-flex min-h-9 items-center gap-1.5 rounded-lg bg-[#0095c9] px-3 py-2 text-[11px] font-bold text-white hover:bg-sky-700 dark:bg-sky-500 dark:text-slate-950';
        button.setAttribute('aria-label', 'Ajouter une norme au groupe sélectionné');
        button.innerHTML = '<span aria-hidden="true">+</span><span>Nouveau</span>';
        button.addEventListener('click', () => {
            if (typeof window.openCreateNormForActiveWg === 'function') window.openCreateNormForActiveWg();
            else window.openCreateNormModal?.();
        });
        header.appendChild(button);
    }

    window.loadAndRenderWGNorms = async function (wgId) {
        const grid = document.getElementById('wg-norms-grid');
        const count = document.getElementById('wg-norms-count');
        if (!grid || !count) return;
        ensureNewNormButton();
        grid.setAttribute('aria-busy', 'true');
        try {
            const response = await window.fetchWithTimeout(`/api/v1/wg/${wgId}/`, {
                headers: { 'X-Requested-With': 'XMLHttpRequest' },
            });
            if (!response.ok) throw new Error(`HTTP ${response.status}`);
            const data = await response.json();
            const norms = data.latest_norms || [];
            count.textContent = `${norms.length} Projet${norms.length > 1 ? 's' : ''}`;
            if (!norms.length) {
                grid.innerHTML = '<div class="col-span-full rounded-xl border border-dashed border-slate-300 p-8 text-center text-xs text-slate-500 dark:border-white/10">Aucune norme associée à ce groupe.</div>';
                return;
            }
            const dark = document.documentElement.classList.contains('dark');
            grid.innerHTML = norms.map(norm => `
                <button type="button" data-norm-id="${Number(norm.id)}" class="group min-h-[118px] w-full rounded-xl border p-3.5 text-left text-xs transition-colors ${dark ? 'border-white/10 bg-black/30 hover:border-sky-400/50' : 'border-slate-200 bg-white shadow-sm hover:border-sky-400'}">
                    <span class="mb-3 flex flex-wrap gap-2">
                        <span class="rounded-md px-2 py-0.5 font-mono text-[9px] font-bold ${dark ? 'bg-sky-500/20 text-sky-300' : 'bg-sky-100 text-sky-800'}">${safeText(norm.reference_number || 'Sans référence')}</span>
                        <span class="rounded-md px-2 py-0.5 text-[9px] font-bold ${norm.status === 'PUBLISHED' ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-500/20 dark:text-emerald-300' : 'bg-amber-100 text-amber-700 dark:bg-amber-500/20 dark:text-amber-300'}">${safeText(norm.status || 'DRAFT')}</span>
                    </span>
                    <span class="mb-1 block line-clamp-2 font-semibold text-slate-800 group-hover:text-sky-700 dark:text-slate-100 dark:group-hover:text-sky-300">${safeText(norm.title || 'Sans titre')}</span>
                    <span class="block line-clamp-2 text-[11px] leading-relaxed text-slate-500 dark:text-slate-400">${safeText(norm.description || 'Aucune description')}</span>
                    <span class="mt-3 block text-[10px] font-bold text-sky-700 dark:text-sky-300">Ouvrir dans l’éditeur →</span>
                </button>
            `).join('');
            grid.querySelectorAll('[data-norm-id]').forEach(button => button.addEventListener('click', () => window.openWGNormInEditor(button.dataset.normId)));
        } catch (error) {
            console.error('Liste des normes indisponible :', error);
            count.textContent = '0 Projet';
            grid.innerHTML = '<p class="col-span-full rounded-xl border border-rose-200 bg-rose-50 p-4 text-center text-xs text-rose-700 dark:border-rose-500/20 dark:bg-rose-500/10 dark:text-rose-300">Chargement impossible. Réessayez.</p>';
        } finally {
            grid.removeAttribute('aria-busy');
        }
    };

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ensureNewNormButton, { once: true });
    else ensureNewNormButton();
})();
