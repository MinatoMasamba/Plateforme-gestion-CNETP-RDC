/* Préférences visuelles locales, propres à chaque utilisateur de ce navigateur. */
(function (root) {
    'use strict';
    const defaults = {size: 100, palette: 'institutional', border: null};
    const palettes = {
        institutional: {accent: '#007ca8', light: '#e5f5fb', dark: '#153747', onDark: '#7dd3fc'},
        forest: {accent: '#047857', light: '#ecfdf5', dark: '#123c32', onDark: '#6ee7b7'},
        violet: {accent: '#6d28d9', light: '#f5f3ff', dark: '#30204f', onDark: '#c4b5fd'},
        slate: {accent: '#475569', light: '#f1f5f9', dark: '#273449', onDark: '#cbd5e1'},
    };
    function normalize(value) {
        value = value && typeof value === 'object' ? value : {};
        return {
            size: [90, 100, 110, 125, 150, 200].includes(Number(value.size)) ? Number(value.size) : defaults.size,
            palette: Object.hasOwn(palettes, value.palette) ? value.palette : defaults.palette,
            border: /^#[0-9a-f]{6}$/i.test(value.border || '') ? value.border.toLowerCase() : null,
        };
    }
    root.CnetpAppearance = {normalize};
    if (typeof document === 'undefined') return;
    function init() {
        const html = document.documentElement;
        if (!document.body) return;
        const key = 'cnetp:appearance:' + (document.body.dataset.appearanceUser || '');
        let value;
        try { value = normalize(JSON.parse(root.localStorage.getItem(key))); }
        catch (_) { value = normalize(null); }
        const settings = document.getElementById('profile-appearance-preferences');
        const size = document.getElementById('appearance-text-size');
        const automatic = document.getElementById('appearance-border-auto');
        const border = document.getElementById('appearance-border-color');
        const status = document.getElementById('appearance-status');
        if (document.body.dataset.appearanceSurface !== 'ctc') {
            const sizes = {xs: '.75rem', sm: '.875rem', base: '1rem', lg: '1.125rem', xl: '1.25rem', '2xl': '1.5rem', '3xl': '1.875rem', '4xl': '2.25rem'};
            for (let px = 8; px <= 36; px += .5) sizes['[' + px + 'px]'] = px + 'px';
            const sheet = document.createElement('style');
            sheet.dataset.appearanceSizes = '';
            sheet.textContent = Object.entries(sizes).map(([name, length]) =>
                'html[data-app-text-adjusted="true"] [class~="text-' + name + '"]{font-size:calc(' + length + ' * var(--app-font-scale)) !important;}'
            ).join('\n');
            document.head.append(sheet);
        }
        function apply() {
            const colors = palettes[value.palette];
            // La taille racine reste relative : le zoom du navigateur et la préférence système continuent de s'appliquer.
            html.style.setProperty('--app-font-scale', value.size / 100);
            html.dataset.appTextAdjusted = String(value.size !== 100);
            html.dataset.appPalette = value.palette;
            html.dataset.appCustomBorder = String(!!value.border);
            html.style.setProperty('--app-accent', colors.accent);
            html.style.setProperty('--app-accent-soft', colors.light);
            html.style.setProperty('--app-accent-dark', colors.dark);
            html.style.setProperty('--app-accent-on-dark', colors.onDark);
            html.style.setProperty('--app-border', value.border || '#94a3b8');
            // Réutilisé par les composants existants et par l’éditeur déplacé dans le body.
            html.style.setProperty('--blue-primary', colors.accent);
            if (size) size.value = String(value.size);
            if (settings) {
                settings.querySelectorAll('[name="appearance-palette"]').forEach(input => { input.checked = input.value === value.palette; });
            }
            if (automatic) automatic.checked = !value.border;
            if (border) {
                border.disabled = automatic ? automatic.checked : false;
                if (value.border) border.value = value.border;
            }
            document.dispatchEvent(new CustomEvent('cnetp:appearance'));
            document.dispatchEvent(new Event('scroll'));
        }
        function persist() {
            apply();
            try {
                root.localStorage.setItem(key, JSON.stringify(value));
                if (status) status.textContent = 'Préférences enregistrées';
            } catch (_) {
                if (status) status.textContent = 'Appliquées pour cette session · stockage indisponible';
            }
        }
        function change(event) {
            // Ces réglages immédiats ne font pas partie de la fiche métier à enregistrer.
            event.stopPropagation();
            if (size && event.target === size) value.size = Number(size.value);
            else if (event.target.name === 'appearance-palette') value.palette = event.target.value;
            else if ((automatic && event.target === automatic) || (border && event.target === border)) {
                value.border = automatic && automatic.checked ? null : (border ? border.value : null);
            } else return;
            value = normalize(value);
            persist();
        }
        if (settings) {
            settings.addEventListener('input', change);
            settings.addEventListener('change', change);
            const reset = document.getElementById('appearance-reset');
            if (reset) reset.addEventListener('click', () => {
                value = normalize(defaults);
                if (border) border.value = '#94a3b8';
                persist();
            });
        }
        root.addEventListener('storage', event => {
            if (event.key !== key && event.key !== null) return;
            try { value = normalize(JSON.parse(event.newValue)); } catch (_) { value = normalize(null); }
            apply();
        });
        apply();
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, {once: true});
    else init();
})(typeof window === 'undefined' ? globalThis : window);
