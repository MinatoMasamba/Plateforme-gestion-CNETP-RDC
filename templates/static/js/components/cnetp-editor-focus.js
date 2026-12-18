/* Agrandissement des cartes de texte, sans modifier l’état des panneaux de travail. */
(function (root) {
    'use strict';
    var state = null;
    var reducedMotion = root.matchMedia('(prefers-reduced-motion: reduce)');
    function editorSurface() { return document.getElementById('ed-editor-surface'); }
    function candidate(target) {
        if (target.closest('dialog[open]')) return null;
        var editor = editorSurface();
        if (editor?.contains(target) && target.closest('.ql-editor, #ed-main-textarea')) return editor;
        if (target.closest('#module-history .nvh-diff')) return target.closest('.nvh-analysis');
        if (target.closest('#module-notes [data-tn-document]')) return target.closest('[data-tn-document-pane]');
        return null;
    }
    function viewportRect() {
        var rect = document.getElementById('workspace-viewport').getBoundingClientRect();
        var dock = document.getElementById('mobile-bottom-nav');
        var bottom = Math.min(root.innerHeight, rect.bottom);
        if (dock && root.getComputedStyle(dock).display !== 'none') bottom = Math.min(bottom, dock.getBoundingClientRect().top);
        var inset = root.innerWidth < 700 ? 6 : 12;
        var top = Math.max(0, rect.top) + inset;
        var left = Math.max(0, rect.left) + inset;
        return { left: left, top: top, width: Math.max(0, Math.min(root.innerWidth, rect.right) - left - inset), height: Math.max(0, bottom - top - inset) };
    }
    function position(node) {
        var rect = viewportRect();
        Object.assign(node.style, { left: rect.left + 'px', top: rect.top + 'px', width: rect.width + 'px', height: rect.height + 'px' });
        return rect;
    }
    function transform(from, to) {
        return 'translate(' + (from.left - to.left) + 'px,' + (from.top - to.top) + 'px) scale(' + (from.width / to.width) + ',' + (from.height / to.height) + ')';
    }
    function selectedRange(editor) {
        var range = editor?.quill.getSelection();
        return range && { index: range.index, length: range.length };
    }
    function textSelection(node) {
        var selection = document.getSelection();
        if (selection?.rangeCount && node.contains(selection.anchorNode) && node.contains(selection.focusNode)) return selection.getRangeAt(0).cloneRange();
        return null;
    }
    function restoreTextSelection(range) {
        if (!range?.startContainer.isConnected) return;
        var selection = document.getSelection();
        selection.removeAllRanges(); selection.addRange(range);
    }
    function open(node) {
        node = node || editorSurface();
        var module = node?.closest('.module-container');
        if (state || !node || !module?.classList.contains('active')) return;
        var originalRect = node.getBoundingClientRect();
        if (!originalRect.width || !originalRect.height) return;
        var isEditor = node.id === 'ed-editor-surface';
        var editor = isEditor ? document.getElementById('ed-main-textarea')?.__cnetpEditor : null;
        var range = selectedRange(editor);
        var nativeRange = editor ? null : textSelection(node);
        var placeholder = document.createElement('div');
        placeholder.className = 'cnetp-editor-placeholder';
        placeholder.style.height = originalRect.height + 'px';
        placeholder.setAttribute('aria-hidden', 'true');
        node.before(placeholder);
        var previous = state = {
            node: node, placeholder: placeholder, style: node.getAttribute('style'), label: node.getAttribute('aria-label'),
            editor: editor, range: range, animation: null, closing: false,
            addedTheme: !isEditor && !node.matches('[data-tn-document-pane]') && !node.classList.contains('norm-version-history'),
        };
        previous.workspace = document.getElementById('workspace-viewport');
        previous.inert = previous.workspace.inert;
        previous.selectionChanged = function (range) {
            if (range) previous.range = { index: range.index, length: range.length };
        };
        if (editor) editor.quill.on('selection-change', previous.selectionChanged);
        previous.button = node.querySelector('[data-editor-restore]');
        if (!previous.button) {
            previous.button = editorSurface().querySelector('[data-editor-restore]').cloneNode(true);
            node.appendChild(previous.button);
            previous.createdButton = true;
        }
        document.body.appendChild(node);
        previous.workspace.inert = true;
        node.classList.add('is-workspace-focused');
        if (previous.addedTheme) node.classList.add('norm-version-history');
        node.setAttribute('aria-label', isEditor ? 'Éditeur de norme agrandi' : 'Document normatif agrandi');
        previous.button.hidden = false;
        var target = position(node);
        if (!reducedMotion.matches) {
            previous.animation = node.animate([
                { transform: transform(originalRect, target), opacity: .86 },
                { transform: 'none', opacity: 1 },
            ], { duration: 280, easing: 'cubic-bezier(.2,.7,.2,1)' });
        }
        if (editor && range) editor.quill.setSelection(range.index, range.length, 'silent');
        else if (!isEditor) {
            node.querySelector('.nvh-diff, [data-tn-document]')?.focus({ preventScroll: true });
            restoreTextSelection(nativeRange);
        }
        previous.observer = new MutationObserver(function () {
            if (!module.classList.contains('active') || !placeholder.isConnected) close(false, false);
        });
        previous.observer.observe(module, { attributes: true, attributeFilter: ['class'], childList: true, subtree: true });
        document.dispatchEvent(new Event('scroll'));
    }
    function close(animate, restoreFocus) {
        if (!state || state.closing) return;
        var previous = state;
        previous.closing = true;
        var node = previous.node;
        var range = selectedRange(previous.editor) || previous.range;
        var nativeRange = previous.editor ? null : textSelection(node);
        var current = node.getBoundingClientRect();
        var target = previous.placeholder.getBoundingClientRect();
        if (previous.animation) previous.animation.cancel();
        function restore() {
            previous.observer.disconnect();
            previous.workspace.inert = previous.inert;
            if (previous.editor) previous.editor.quill.off('selection-change', previous.selectionChanged);
            previous.button.hidden = true;
            if (previous.createdButton) previous.button.remove();
            node.classList.remove('is-workspace-focused');
            if (previous.addedTheme) node.classList.remove('norm-version-history');
            if (previous.label === null) node.removeAttribute('aria-label');
            else node.setAttribute('aria-label', previous.label);
            if (previous.style === null) node.removeAttribute('style');
            else node.setAttribute('style', previous.style);
            if (previous.placeholder.isConnected) previous.placeholder.replaceWith(node);
            else node.remove();
            if (previous.animation) previous.animation.cancel();
            state = null;
            if (restoreFocus !== false) {
                if (previous.editor && range) previous.editor.quill.setSelection(range.index, range.length, 'silent');
                else if (node.isConnected) {
                    node.querySelector('.nvh-diff, .ql-editor, [data-tn-document]')?.focus({ preventScroll: true });
                    restoreTextSelection(nativeRange);
                }
            }
            document.dispatchEvent(new Event('scroll'));
        }
        if (animate === false || reducedMotion.matches || !target.width) { restore(); return; }
        previous.animation = node.animate([
            { transform: 'none', opacity: 1 },
            { transform: transform(target, current), opacity: .86 },
        ], { duration: 230, easing: 'cubic-bezier(.4,0,.8,.3)', fill: 'both' });
        previous.animation.onfinish = restore;
    }
    document.addEventListener('click', function (event) {
        if (event.target.closest('[data-editor-restore]')) { event.preventDefault(); close(); return; }
        var node = candidate(event.target);
        if (node) open(node);
    });
    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape' && state) {
            if (document.querySelector('.cnetp-math-dialog[open], .cnetp-selection-dialog[open], .cnetp-rt-table-dialog[open], .cnetp-image-panel:not([hidden]), .cnetp-rt-link:not(.hidden)')) return;
            event.preventDefault(); close();
        }
        if (event.altKey && event.key === 'Enter') {
            var node = candidate(event.target);
            if (state?.node.contains(event.target)) { event.preventDefault(); close(); }
            else if (node) { event.preventDefault(); open(node); }
        }
    });
    root.addEventListener('resize', function () { if (state && !state.closing) position(state.node); });
    root.CnetpEditorFocus = { open: open, close: close, isOpen: function () { return !!state; } };
})(window);
