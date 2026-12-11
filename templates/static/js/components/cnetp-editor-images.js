/* Illustrations privées : collage, téléversement et réglages conservés dans le document. */
(function (root) {
    'use strict';
    var registered = false;
    function normalized(value) {
        return root.CnetpRichText.parseImage(root.CnetpRichText.serializeImage(value));
    }
    function register(Quill) {
        if (registered) return;
        var Embed = Quill.import('blots/embed');
        class Illustration extends Embed {
            static create(value) {
                var node = super.create();
                var data = value.pending ? value : normalized(value);
                if (data.pending && !/^blob:/.test(data.url)) throw new Error('Aperçu image invalide');
                node.dataset.image = JSON.stringify(data);
                node.setAttribute('contenteditable', 'false');
                node.setAttribute('tabindex', '0');
                node.setAttribute('aria-label', 'Illustration : ' + (data.alt || 'sans légende') + '. Double-cliquez pour ajuster.');
                var figure = document.createElement('span');
                figure.className = 'cnetp-image-content';
                var image = document.createElement('img');
                image.src = data.url;
                image.alt = data.alt || '';
                image.draggable = false;
                image.style.width = (320 * (data.zoom || 100) / 100) + 'px';
                image.style.transform = 'translate(' + (data.x || 0) + 'px,' + (data.y || 0) + 'px)';
                figure.appendChild(image);
                if (data.alt) {
                    var caption = document.createElement('span');
                    caption.className = 'cnetp-image-caption';
                    caption.textContent = data.alt;
                    figure.appendChild(caption);
                }
                if (data.pending) {
                    node.classList.add('is-uploading');
                    var badge = document.createElement('span');
                    badge.className = 'cnetp-image-badge';
                    badge.textContent = 'Téléversement…';
                    figure.appendChild(badge);
                }
                node.appendChild(figure);
                return node;
            }
            static value(node) {
                return JSON.parse(node.dataset.image);
            }
        }
        Illustration.blotName = 'cnetpImage';
        Illustration.tagName = 'SPAN';
        Illustration.className = 'cnetp-rt-figure';
        Quill.register(Illustration, true);
        registered = true;
    }
    function attach(config) {
        var quill = config.quill, wrapper = config.wrapper, host = config.host;
        var options = config.options, current = null, count = 0, pickRange = null;
        var input = document.createElement('input');
        input.type = 'file';
        input.accept = 'image/png,image/jpeg,image/webp';
        input.hidden = true;
        wrapper.appendChild(input);
        var status = document.createElement('div');
        status.className = 'cnetp-image-status';
        status.setAttribute('role', 'status');
        status.setAttribute('aria-live', 'polite');
        wrapper.appendChild(status);
        var panel = document.createElement('section');
        panel.className = 'cnetp-image-panel';
        panel.hidden = true;
        panel.setAttribute('role', 'dialog');
        panel.setAttribute('aria-label', 'Ajuster l’image');
        function stepper(key, label, unit, min, max, step, left, right) {
            return '<label class="cnetp-image-field"><span>' + label + '<small>' + unit + '</small></span>'
                + '<span class="cnetp-image-stepper"><button type="button" data-adjust="' + key + '" data-direction="-1" aria-label="Diminuer ' + label + '">' + left + '</button>'
                + '<input aria-label="' + label + '" data-value="' + key + '" type="number" min="' + min + '" max="' + max + '" step="' + step + '">'
                + '<button type="button" data-adjust="' + key + '" data-direction="1" aria-label="Augmenter ' + label + '">' + right + '</button></span></label>';
        }
        panel.innerHTML = '<header><span class="cnetp-image-panel-icon" aria-hidden="true"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-5-5L5 21"/></svg></span><div><strong>Ajuster l’image</strong><p>Réglages en direct</p></div>'
            + '<button type="button" data-image-action="close" aria-label="Fermer les réglages">×</button></header>'
            + '<div class="cnetp-image-controls">'
            + stepper('zoom', 'Zoom', '%', 25, 200, 5, '−', '+')
            + '<input class="cnetp-image-range" aria-label="Curseur de zoom" type="range" min="25" max="200" step="5">'
            + '<div class="cnetp-image-axes">' + stepper('x', 'Position X', 'px', -200, 200, 5, '←', '→')
            + stepper('y', 'Position Y', 'px', -200, 200, 5, '↑', '↓') + '</div>'
            + '<label class="cnetp-image-graduation">Graduation des flèches<select aria-label="Graduation des flèches"><option value="1">1 px</option><option value="5" selected>5 px</option><option value="10">10 px</option></select></label>'
            + '<label class="cnetp-image-legend">Légende et texte alternatif<input type="text" data-value="alt" maxlength="180" placeholder="Décrivez cette illustration…"></label>'
            + '</div><footer><button type="button" data-image-action="reset">Réinitialiser</button>'
            + '<button type="button" class="cnetp-image-done" data-image-action="close">Terminer</button></footer>';
        document.body.appendChild(panel);
        function figureAt(index) {
            return Array.from(quill.root.querySelectorAll('.cnetp-rt-figure')).find(function (node) {
                var blot = root.Quill.find(node);
                return blot && quill.getIndex(blot) === index;
            });
        }
        function close() {
            if (current) current.classList.remove('is-selected');
            current = null;
            panel.hidden = true;
        }
        function reposition() {
            if (!current || !current.isConnected || !wrapper.isConnected) { close(); return; }
            var rect = current.querySelector('img').getBoundingClientRect();
            var width = panel.offsetWidth, height = panel.offsetHeight;
            var left = rect.right + 16;
            if (left + width > root.innerWidth - 12) left = rect.left - width - 16;
            if (left < 12) left = Math.max(12, root.innerWidth - width - 12);
            panel.style.left = Math.max(12, Math.min(left, root.innerWidth - width - 12)) + 'px';
            panel.style.top = Math.max(12, Math.min(rect.top, root.innerHeight - height - 12)) + 'px';
        }
        function refresh() {
            if (!current) return;
            var data = JSON.parse(current.dataset.image);
            panel.querySelectorAll('[data-value]').forEach(function (field) { if (field.value !== String(data[field.dataset.value])) field.value = data[field.dataset.value]; });
            panel.querySelector('[type="range"]').value = data.zoom;
            reposition();
        }
        function open(node) {
            if (!quill.isEnabled() || !node || JSON.parse(node.dataset.image).pending) return;
            close();
            current = node;
            current.classList.add('is-selected');
            panel.hidden = false;
            refresh();
            panel.querySelector('[data-value="zoom"]').focus({ preventScroll: true });
        }
        function update(values, preserveFocus) {
            if (!current || !current.isConnected || !quill.isEnabled()) { close(); return; }
            var blot = root.Quill.find(current);
            if (!blot) { close(); return; }
            var data = Object.assign({}, JSON.parse(current.dataset.image), values);
            data.zoom = Math.min(200, Math.max(25, Math.round(Number(data.zoom) || 100)));
            data.x = Math.min(200, Math.max(-200, Math.round(Number(data.x) || 0)));
            data.y = Math.min(200, Math.max(-200, Math.round(Number(data.y) || 0)));
            var index = quill.getIndex(blot);
            var focus = document.activeElement;
            var Delta = root.Quill.import('delta');
            current = null;
            quill.updateContents(new Delta().retain(index).delete(1).insert({ cnetpImage: normalized(data) }), 'user');
            current = figureAt(index);
            current.classList.add('is-selected');
            refresh();
            if (preserveFocus && focus) focus.focus({ preventScroll: true });
        }
        panel.addEventListener('click', function (event) {
            var button = event.target.closest('button');
            if (!button) return;
            if (button.dataset.imageAction === 'close') { close(); host.focus(); return; }
            if (button.dataset.imageAction === 'reset') { update({ zoom: 100, x: 0, y: 0 }, true); return; }
            if (button.dataset.adjust && current) {
                var key = button.dataset.adjust;
                var step = key === 'zoom' ? 5 : Number(panel.querySelector('select').value);
                var data = JSON.parse(current.dataset.image);
                var values = {}; values[key] = data[key] + Number(button.dataset.direction) * step;
                update(values, true);
            }
        });
        panel.addEventListener('input', function (event) {
            var key = event.target.dataset.value;
            if (event.target.type === 'range') key = 'zoom';
            if (!key || event.target.value === '' && key !== 'alt') return;
            var value = {}; value[key] = event.target.value;
            update(value, true);
        });
        host.addEventListener('click', function (event) {
            var node = event.target.closest('.cnetp-rt-figure');
            if (node) { event.preventDefault(); event.stopPropagation(); open(node); }
        });
        host.addEventListener('keydown', function (event) {
            if (event.key === 'Enter' && event.target.closest('.cnetp-rt-figure')) {
                event.preventDefault(); open(event.target.closest('.cnetp-rt-figure'));
            }
        });
        document.addEventListener('pointerdown', function (event) {
            if (!panel.hidden && !panel.contains(event.target) && !current?.contains(event.target)) close();
        });
        document.addEventListener('keydown', function (event) {
            if (event.key === 'Escape' && !panel.hidden) { close(); quill.focus(); }
        });
        root.addEventListener('resize', function () { if (!panel.hidden) reposition(); });
        document.addEventListener('scroll', function () { if (!panel.hidden) reposition(); }, true);
        quill.on('text-change', function () {
            if (current && !current.isConnected) close();
        });
        var Delta = root.Quill.import('delta');
        quill.clipboard.addMatcher('IMG', function () { return new Delta(); });
        function csrf() {
            var cookie = document.cookie.split(';').map(function (part) { return part.trim(); }).find(function (part) { return part.startsWith('csrftoken='); });
            return cookie ? decodeURIComponent(cookie.slice(10)) : '';
        }
        async function upload(file, range) {
            if (!quill.isEnabled()) return;
            var norme = options.imageDocumentId && options.imageDocumentId();
            if (!norme) { status.textContent = 'Sélectionnez un document avant d’insérer une image.'; return; }
            if (!['image/png', 'image/jpeg', 'image/webp'].includes(file.type) || file.size > 5 * 1024 * 1024) {
                status.textContent = 'Utilisez une image JPEG, PNG ou WebP de 5 Mo maximum.'; return;
            }
            close();
            var preview = URL.createObjectURL(file), node = null;
            count++; wrapper.dataset.uploading = 'true';
            if (options.onImageBusy) options.onImageBusy(true);
            status.textContent = 'Téléversement de l’image…';
            try {
                range = range || quill.getSelection() || { index: Math.max(0, quill.getLength() - 1), length: 0 };
                var index = Math.min(range.index, quill.getLength() - 1);
                if (range.length) quill.deleteText(index, range.length, 'user');
                if (index > 0 && quill.getText(index - 1, 1) !== '\n') {
                    quill.insertText(index, '\n', 'user'); index++;
                }
                quill.insertEmbed(index, 'cnetpImage', { pending: true, url: preview, zoom: 100, x: 0, y: 0, alt: '' }, 'silent');
                quill.insertText(index + 1, '\n', 'silent');
                quill.formatLine(index, 1, { header: false, list: false, blockquote: false }, 'silent');
                node = figureAt(index);
                quill.setSelection(index + 2, 0, 'silent');
                var form = new FormData(); form.append('image', file);
                var request = root.fetchWithTimeout || root.fetch.bind(root);
                var response = await request('/api/v1/norms/' + norme + '/images/', {
                    method: 'POST', credentials: 'same-origin', headers: { 'X-CSRFToken': csrf() }, body: form,
                });
                var data = await response.json();
                if (!response.ok) {
                    var message = Array.isArray(data.image) ? data.image[0] : data.image;
                    throw new Error(message || data.detail || 'Téléversement impossible.');
                }
                if (!node.isConnected || String(options.imageDocumentId()) !== String(norme)) return;
                var blot = root.Quill.find(node), position = quill.getIndex(blot);
                quill.deleteText(position, 1, 'silent');
                quill.insertEmbed(position, 'cnetpImage', normalized({ norme: data.norme, id: data.id, zoom: 100, x: 0, y: 0, alt: '' }), 'user');
                status.textContent = 'Image ajoutée. Double-cliquez dessus pour l’ajuster.';
            } catch (error) {
                if (node && node.isConnected) {
                    var failed = root.Quill.find(node);
                    if (failed) quill.deleteText(quill.getIndex(failed), 1, 'silent');
                }
                status.textContent = error.message || 'Téléversement impossible. Réessayez.';
            } finally {
                URL.revokeObjectURL(preview);
                count--; wrapper.dataset.uploading = count ? 'true' : 'false';
                config.changed();
                if (options.onImageBusy) options.onImageBusy(count > 0);
            }
        }
        input.addEventListener('change', function () {
            if (input.files[0]) upload(input.files[0], pickRange);
            input.value = '';
        });
        quill.root.addEventListener('paste', function (event) {
            var items = Array.from(event.clipboardData?.items || []);
            var item = items.find(function (candidate) { return candidate.kind === 'file' && candidate.type.startsWith('image/'); });
            if (!item) return;
            event.preventDefault(); event.stopImmediatePropagation();
            var file = item.getAsFile();
            if (file) upload(file, quill.getSelection());
        }, true);
        quill.root.addEventListener('drop', function (event) {
            var file = Array.from(event.dataTransfer?.files || []).find(function (candidate) { return candidate.type.startsWith('image/'); });
            if (!file) return;
            event.preventDefault(); event.stopImmediatePropagation();
            var selection = quill.getSelection();
            var caret = document.caretRangeFromPoint?.(event.clientX, event.clientY);
            if (caret && quill.root.contains(caret.startContainer)) {
                var leaf = root.Quill.find(caret.startContainer, true);
                if (leaf) selection = { index: quill.getIndex(leaf) + caret.startOffset, length: 0 };
            }
            upload(file, selection);
        }, true);
        return { close: close, pick: function () {
            if (!quill.isEnabled()) return;
            pickRange = quill.getSelection() || pickRange;
            input.click();
        } };
    }
    root.CnetpEditorImages = { register: register, attach: attach };
})(window);
