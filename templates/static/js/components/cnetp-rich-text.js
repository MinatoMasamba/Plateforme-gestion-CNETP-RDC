/*
 * Markdown CNE-ITP ↔ Delta Quill, et pont entre l'éditeur Quill et le
 * <textarea> source de /app/. Miroir de apps/norms/rich_text.py et de
 * flutter_app/lib/core/rich_text/cnetp_markdown.dart : toute évolution du
 * dialecte doit être répercutée dans les trois implémentations.
 */
(function (root) {
    'use strict';

    var FORMAT_PLAIN = 'plain';
    var FORMAT_MD = 'md';
    var COLORS = { bleu: '#0095c9', rouge: '#db3832', nuit: '#0a2540' };
    var SIZES = { petit: 'small', grand: 'large', 'tres-grand': 'huge' };
    var HIGHLIGHT = '#fff24b';

    var RAW_HTML = /(?<!\\)<\s*\/?\s*[a-zA-Z!]/;
    var STYLED = /\[((?:\\.|[^\[\]\\\n])+)\]\{([^{}\n]+)\}/y;
    var HEADING = /^(#{1,3})\s+(.+)$/;
    var LIST = /^(?:(-)|(\d+)\.)\s+(.+)$/;
    var QUOTE = /^>\s?(.*)$/;
    var BLOCK_LIKE = /^(?:#|>|-\s|\d+\.\s)/;

    function RichTextError(message) {
        this.name = 'RichTextError';
        this.message = message;
    }
    RichTextError.prototype = Object.create(Error.prototype);

    function fail(message) { throw new RichTextError(message); }

    function splitLines(value) {
        if (!value) return [];
        var lines = value.split(/\r\n|\r|\n/);
        if (lines.length && lines[lines.length - 1] === '') lines.pop();
        return lines;
    }

    function safeUrl(value) {
        var url = String(value || '').trim();
        for (var i = 0; i < url.length; i++) {
            var code = url.charCodeAt(i);
            if (code < 33 || code === 127) fail('Lien contenant des espaces ou caractères interdits');
        }
        var match = /^([a-zA-Z][a-zA-Z0-9+.-]*):(.*)$/.exec(url);
        if (!match) fail('Lien interdit : seuls http, https et mailto sont acceptés');
        var scheme = match[1].toLowerCase();
        if (['http', 'https', 'mailto'].indexOf(scheme) < 0) {
            fail('Lien interdit : seuls http, https et mailto sont acceptés');
        }
        if (scheme !== 'mailto' && !/^\/\/[^\/?#]+/.test(match[2])) fail('Lien absolu incomplet');
        if (scheme === 'mailto' && !match[2]) fail('Adresse mailto vide');
        return url;
    }

    function isSafeUrl(url) {
        try { safeUrl(url); return true; } catch (e) { return false; }
    }

    function styleAttrs(attributes) {
        var result = {};
        attributes.split('|').forEach(function (item) {
            var separator = item.indexOf('=');
            if (separator < 0) fail('Attribut de style invalide');
            var key = item.slice(0, separator).trim();
            var value = item.slice(separator + 1).trim();
            if (key === 'taille') {
                if (!SIZES[value]) fail('Taille de texte inconnue : ' + value);
                result.size = SIZES[value];
            } else if (key === 'couleur') {
                if (!COLORS[value]) fail('Couleur de texte inconnue : ' + value);
                result.color = COLORS[value];
            } else if (key === 'position') {
                if (!['exposant', 'indice'].includes(value)) fail('Position de texte inconnue : ' + value);
                result.script = value === 'exposant' ? 'super' : 'sub';
            } else if (key === 'surlignage') {
                if (value !== 'jaune') fail('Surlignage inconnu : ' + value);
                result.background = HIGHLIGHT;
            } else {
                fail('Attribut non autorisé : ' + key);
            }
        });
        return result;
    }

    function findClosing(text, marker, position) {
        var escaped = false;
        for (var index = position; index < text.length; index++) {
            var char = text[index];
            if (escaped) escaped = false;
            else if (char === '\\') escaped = true;
            else if (text.startsWith(marker, index)) return index;
        }
        return -1;
    }

    function findLinkEnd(text, position) {
        var depth = 0;
        for (var index = position; index < text.length; index++) {
            var char = text[index];
            if (char === '\n') break;
            if (char === '(') depth++;
            else if (char === ')') {
                if (depth === 0) return index;
                depth--;
            }
        }
        return -1;
    }

    function apply(runs, attrs) {
        return runs.map(function (run) {
            return { text: run.text, attrs: Object.assign({}, attrs, run.attrs) };
        });
    }

    var MARKERS = [['**', 'bold'], ['++', 'underline'], ['*', 'italic']];

    function inline(text, start, closing, depth) {
        start = start || 0;
        depth = depth || 0;
        if (depth > 30) fail('Mise en forme trop profondément imbriquée');
        var runs = [];
        var index = start;
        while (index < text.length) {
            if (closing && text.startsWith(closing, index)) return { runs: runs, end: index + closing.length };
            var char = text[index];
            if (char === '\\') {
                if (index + 1 >= text.length) fail("Caractère d'échappement sans valeur");
                runs.push({ text: text[index + 1], attrs: {} });
                index += 2;
                continue;
            }
            if (char === '[') {
                STYLED.lastIndex = index;
                var styled = STYLED.exec(text);
                if (styled) {
                    var inner = inline(styled[1]);
                    if (inner.end < styled[1].length) fail('Libellé de style invalide');
                    runs = runs.concat(apply(inner.runs, styleAttrs(styled[2])));
                    index = STYLED.lastIndex;
                    continue;
                }
                var labelEnd = text.indexOf('](', index + 1);
                if (labelEnd > -1) {
                    var label = text.slice(index + 1, labelEnd);
                    var urlStart = labelEnd + 2;
                    var urlEnd = findLinkEnd(text, urlStart);
                    if (urlEnd === -1) fail('Lien non fermé');
                    var linkInner = inline(label);
                    if (linkInner.end < label.length) fail('Libellé de lien invalide');
                    var url = safeUrl(text.slice(urlStart, urlEnd));
                    runs = runs.concat(apply(linkInner.runs, { link: url }));
                    index = urlEnd + 1;
                    continue;
                }
            }
            var matched = false;
            for (var m = 0; m < MARKERS.length; m++) {
                var marker = MARKERS[m][0];
                if (text.startsWith(marker, index)) {
                    if (findClosing(text, marker, index + marker.length) < 0) {
                        fail('Marqueur « ' + marker + ' » non fermé');
                    }
                    var wrapped = inline(text, index + marker.length, marker, depth + 1);
                    var attr = {};
                    attr[MARKERS[m][1]] = true;
                    runs = runs.concat(apply(wrapped.runs, attr));
                    index = wrapped.end;
                    matched = true;
                    break;
                }
            }
            if (!matched) {
                runs.push({ text: char, attrs: {} });
                index++;
            }
        }
        if (closing) fail('Marqueur « ' + closing + ' » non fermé');
        return { runs: runs, end: index };
    }

    function inlineLine(line, number) {
        try {
            var result = inline(line);
            if (result.end !== line.length) fail('Contenu riche incomplet');
            return result.runs;
        } catch (error) {
            fail(error.message + ' (ligne ' + number + ')');
        }
    }

    var IMAGE_MARKUP = /^!\[((?:\\.|[^\]\\\n])*)\]\(\/api\/v1\/norms\/([1-9][0-9]*)\/images\/([0-9a-f]{32})\/\)\{zoom=([0-9]+)\|x=(-?[0-9]+)\|y=(-?[0-9]+)\}$/;

    function parseImage(source) {
        var match = IMAGE_MARKUP.exec(source);
        if (!match) fail('Illustration invalide : utilisez le bouton Image ou le collage.');
        var value = { alt: match[1].replace(/\\(.)/g, '$1'), norme: Number(match[2]), id: match[3],
            zoom: Number(match[4]), x: Number(match[5]), y: Number(match[6]) };
        if (value.zoom < 25 || value.zoom > 200 || Math.abs(value.x) > 200 || Math.abs(value.y) > 200) fail('Réglage image hors limites');
        value.url = '/api/v1/norms/' + value.norme + '/images/' + value.id + '/';
        return value;
    }

    function serializeImage(value) {
        var alt = String(value.alt || '').replace(/[\\\[\]<]/g, '\\$&').replace(/[\r\n]/g, ' ');
        var source = '![' + alt + '](/api/v1/norms/' + value.norme + '/images/' + value.id + '/)'
            + '{zoom=' + value.zoom + '|x=' + value.x + '|y=' + value.y + '}';
        parseImage(source);
        return source;
    }

    function plainOf(runs) {
        return runs.map(function (run) { return run.text; }).join('');
    }

    function tableCells(line) {
        var value = String(line || '').trim();
        if (value.charAt(0) === '|') value = value.slice(1);
        if (value.charAt(value.length - 1) === '|') value = value.slice(0, -1);
        var cells = [], cell = '', escaped = false;
        for (var i = 0; i < value.length; i++) {
            var char = value[i];
            if (escaped) { cell += char; escaped = false; }
            else if (char === '\\') escaped = true;
            else if (char === '|') { cells.push(cell.trim()); cell = ''; }
            else cell += char;
        }
        if (escaped) cell += '\\';
        cells.push(cell.trim());
        return cells;
    }

    function isTableSeparator(line) {
        var cells = tableCells(line);
        return cells.length > 1 && cells.every(function (cell) { return /^:?-{3,}:?$/.test(cell); });
    }

    function isTableRow(line) {
        return String(line || '').indexOf('|') >= 0 && tableCells(line).length > 1;
    }

    function parseLines(source, format) {
        var lines = splitLines(source || '');
        if (format === FORMAT_PLAIN) {
            return lines.map(function (line) {
                return line ? { kind: 'paragraph', runs: [{ text: line, attrs: {} }] } : { kind: 'empty', runs: [] };
            });
        }
        if (format !== FORMAT_MD) fail('Format de contenu inconnu : ' + format);
        if (RAW_HTML.test(source || '')) fail('Le HTML brut n’est pas autorisé');
        var parsed = [];
        for (var cursor = 0; cursor < lines.length; cursor++) {
            var raw = lines[cursor];
            var stripped = raw.trim();
            var number = cursor + 1;
            if (isTableRow(raw) && cursor + 1 < lines.length && isTableSeparator(lines[cursor + 1])) {
                var rows = [tableCells(raw)];
                cursor += 2;
                while (cursor < lines.length && isTableRow(lines[cursor])) rows.push(tableCells(lines[cursor++]));
                cursor--;
                var width = rows[0].length;
                rows = rows.map(function (row) {
                    while (row.length < width) row.push('');
                    return row.slice(0, width);
                });
                parsed.push({ kind: 'table', rows: rows, runs: [] });
                continue;
            }
            if (!stripped) { parsed.push({ kind: 'empty', runs: [] }); continue; }
            if (stripped.startsWith('![')) {
                var image = parseImage(stripped);
                parsed.push({ kind: 'image', image: image, runs: [{ text: image.alt || 'Illustration', attrs: {} }] });
                continue;
            }
            var heading = HEADING.exec(stripped);
            if (heading) { parsed.push({ kind: 'heading', level: heading[1].length, runs: inlineLine(heading[2], number) }); continue; }
            var item = LIST.exec(stripped);
            if (item) {
                var ordered = item[2] !== undefined;
                parsed.push({
                    kind: ordered ? 'ordered' : 'bullet',
                    marker: ordered ? item[2] + '.' : '-',
                    runs: inlineLine(item[3], number),
                });
                continue;
            }
            var quote = QUOTE.exec(stripped);
            if (quote) parsed.push({ kind: 'quote', runs: inlineLine(quote[1], number) });
            else parsed.push({ kind: 'paragraph', runs: inlineLine(stripped, number) });
        }
        return parsed;
    }

    function validate(source, format) {
        parseLines(source, format || FORMAT_MD);
    }

    function toPlain(source, format) {
        format = format || FORMAT_MD;
        if (format === FORMAT_PLAIN) return source || '';
        var lines = parseLines(source, format);
        var blocks = [];
        var index = 0;
        while (index < lines.length) {
            var line = lines[index];
            if (line.kind === 'empty') { index++; continue; }
            if (line.kind === 'heading' || line.kind === 'image') { blocks.push(plainOf(line.runs)); index++; continue; }
            var group = [];
            var kind = line.kind;
            while (index < lines.length && lines[index].kind === kind) {
                var current = lines[index];
                group.push(kind === 'bullet' || kind === 'ordered'
                    ? current.marker + ' ' + plainOf(current.runs)
                    : plainOf(current.runs));
                index++;
            }
            blocks.push(group.join('\n'));
        }
        return blocks.join('\n\n');
    }

    function sameAttrs(a, b) {
        a = a || {};
        b = b || {};
        var keys = Object.keys(a);
        if (keys.length !== Object.keys(b).length) return false;
        return keys.every(function (key) { return a[key] === b[key]; });
    }

    function toDelta(source, format) {
        format = format || FORMAT_MD;
        var lines;
        try {
            lines = parseLines(source, format);
        } catch (error) {
            // Un contenu invalide est affiché tel quel plutôt que perdu.
            lines = parseLines(source, FORMAT_PLAIN);
        }
        var ops = [];
        lines.forEach(function (line) {
            if (line.kind === 'table') {
                line.rows.forEach(function (row, rowIndex) {
                    var rowId = 'row-' + Math.random().toString(36).slice(2, 8) + '-' + rowIndex;
                    row.forEach(function (cell) {
                        inlineLine(cell, 1).forEach(function (run) {
                            if (!run.text) return;
                            var op = { insert: run.text };
                            if (Object.keys(run.attrs).length) op.attributes = Object.assign({}, run.attrs);
                            ops.push(op);
                        });
                        ops.push({ insert: '\n', attributes: { table: rowId } });
                    });
                });
                return;
            }
            if (line.kind === 'image') {
                ops.push({ insert: { cnetpImage: line.image } }, { insert: '\n' });
                return;
            }
            line.runs.forEach(function (run) {
                if (!run.text) return;
                var op = { insert: run.text };
                if (Object.keys(run.attrs).length) op.attributes = Object.assign({}, run.attrs);
                ops.push(op);
            });
            var block = null;
            if (line.kind === 'heading') block = { header: line.level };
            else if (line.kind === 'bullet') block = { list: 'bullet' };
            else if (line.kind === 'ordered') block = { list: 'ordered' };
            else if (line.kind === 'quote') block = { blockquote: true };
            ops.push(block ? { insert: '\n', attributes: block } : { insert: '\n' });
        });
        if (!ops.length) ops.push({ insert: '\n' });
        var merged = [];
        ops.forEach(function (op) {
            var previous = merged[merged.length - 1];
            if (previous && op.insert !== '\n' && typeof previous.insert === 'string'
                && !previous.insert.endsWith('\n') && sameAttrs(previous.attributes, op.attributes)) {
                previous.insert += op.insert;
            } else {
                merged.push(Object.assign({}, op));
            }
        });
        return merged;
    }

    function escape(text) {
        return text.replace(/[\\*+\[\]<]/g, '\\$&');
    }

    function normalizeColor(value) {
        if (typeof value !== 'string') return null;
        var rgb = /^rgba?\((\d+),\s*(\d+),\s*(\d+)/i.exec(value.trim());
        if (rgb) {
            return '#' + rgb.slice(1, 4).map(function (part) {
                return ('0' + Number(part).toString(16)).slice(-2);
            }).join('');
        }
        return value.trim().toLowerCase();
    }

    function keyOf(map, value) {
        var normalized = normalizeColor(value);
        for (var key in map) {
            if (map[key] === normalized) return key;
        }
        return null;
    }

    function serializeRun(text, attrs) {
        var value = escape(text);
        if (attrs.underline === true) value = '++' + value + '++';
        if (attrs.italic === true) value = '*' + value + '*';
        if (attrs.bold === true) value = '**' + value + '**';
        var styles = [];
        var size = keyOf(SIZES, attrs.size);
        var color = keyOf(COLORS, attrs.color);
        if (size) styles.push('taille=' + size);
        if (color) styles.push('couleur=' + color);
        if (normalizeColor(attrs.background) === HIGHLIGHT) styles.push('surlignage=jaune');
        if (attrs.script === 'super') styles.push('position=exposant');
        if (attrs.script === 'sub') styles.push('position=indice');
        if (styles.length) value = '[' + value + ']{' + styles.join('|') + '}';
        if (typeof attrs.link === 'string' && isSafeUrl(attrs.link)) {
            var url = attrs.link.trim();
            var depth = 0;
            for (var i = 0; i < url.length; i++) {
                if (url[i] === '(') depth++;
                if (url[i] === ')' && --depth < 0) break;
            }
            if (depth !== 0) url = url.replace(/\(/g, '%28').replace(/\)/g, '%29');
            value = '[' + value + '](' + url + ')';
        }
        return value;
    }

    function fromDelta(ops) {
        var output = [];
        var runs = [];
        var ordered = 0;
        var tableId = null;
        var tableRows = [];
        var tableRow = [];

        function flushTableRow() {
            if (tableRow.length) tableRows.push(tableRow);
            tableRow = [];
        }

        function flushTable() {
            flushTableRow();
            if (!tableRows.length) { tableId = null; return; }
            var width = Math.max.apply(null, tableRows.map(function (row) { return row.length; }));
            while (tableRows.length && output.length && output[output.length - 1] !== '') output.push('');
            output.push('| ' + tableRows[0].concat(new Array(Math.max(0, width - tableRows[0].length)).fill('')).map(function (cell) { return cell.replace(/\|/g, '\\|'); }).join(' | ') + ' |');
            output.push('| ' + new Array(width).fill('---').join(' | ') + ' |');
            tableRows.slice(1).forEach(function (row) {
                while (row.length < width) row.push('');
                output.push('| ' + row.map(function (cell) { return cell.replace(/\|/g, '\\|'); }).join(' | ') + ' |');
            });
            output.push('');
            tableRows = [];
            tableId = null;
        }

        function closeLine(attrs) {
            var merged = [];
            runs.forEach(function (run) {
                if (!run.text) return;
                var last = merged[merged.length - 1];
                if (last && !last.image && !run.image && sameAttrs(last.attrs, run.attrs)) last.text += run.text;
                else merged.push({ text: run.text, attrs: run.attrs, image: run.image });
            });
            // Une illustration reste un bloc autonome, même insérée dans un titre ou une liste.
            if (merged.some(function (run) { return !!run.image; })) {
                var fragment = [];
                function flushFragment() {
                    if (fragment.length) output.push(fragment.join(''));
                    fragment = [];
                }
                merged.forEach(function (run) {
                    if (run.image) { flushFragment(); output.push(serializeImage(run.image)); }
                    else fragment.push(serializeRun(run.text, run.attrs));
                });
                flushFragment();
                ordered = 0;
                runs = [];
                return;
            }
            var plain = plainOf(merged);
            var line = merged.map(function (run) { return run.image ? serializeImage(run.image) : serializeRun(run.text, run.attrs); }).join('');
            if (typeof attrs.table === 'string') {
                if (tableId !== attrs.table) { flushTableRow(); tableId = attrs.table; }
                tableRow.push(line.trim());
                runs = [];
                return;
            }
            flushTable();
            var header = attrs.header;
            var list = attrs.list;
            ordered = list === 'ordered' ? ordered + 1 : 0;
            if (!plain.trim()) {
                output.push('');
            } else if (typeof header === 'number' && header > 0) {
                output.push('#'.repeat(Math.min(Math.max(header, 1), 3)) + ' ' + line);
            } else if (list === 'bullet' || list === 'checked' || list === 'unchecked') {
                output.push('- ' + line);
            } else if (list === 'ordered') {
                output.push(ordered + '. ' + line);
            } else if (attrs.blockquote === true) {
                output.push('> ' + line);
            } else {
                line = line.trim();
                var match = BLOCK_LIKE.exec(line);
                if (match) {
                    var dot = match[0].indexOf('.');
                    line = dot > 0 ? line.slice(0, dot) + '\\' + line.slice(dot) : '\\' + line;
                }
                output.push(line);
            }
            runs = [];
        }

        (ops || []).forEach(function (op) {
            if (op && op.insert && op.insert.cnetpImage) {
                var image = op.insert.cnetpImage;
                if (!image.pending) runs.push({ text: '\ufffc', attrs: {}, image: image });
                return;
            }
            if (!op || typeof op.insert !== 'string') return;
            var attrs = op.attributes || {};
            var parts = op.insert.split('\n');
            parts.forEach(function (part, index) {
                if (part) runs.push({ text: part, attrs: Object.assign({}, attrs) });
                if (index < parts.length - 1) closeLine(attrs);
            });
        });
        if (runs.length) closeLine({});
        flushTable();
        while (output.length && output[output.length - 1] === '') output.pop();
        return output.join('\n');
    }

    /** Markdown normalisé d'un contenu stocké (texte brut converti une fois). */
    function normalize(source, format) {
        return fromDelta(toDelta(source || '', format || FORMAT_MD));
    }

    var api = {
        FORMAT_PLAIN: FORMAT_PLAIN,
        FORMAT_MD: FORMAT_MD,
        COLORS: COLORS,
        SIZES: SIZES,
        HIGHLIGHT: HIGHLIGHT,
        RichTextError: RichTextError,
        isSafeUrl: isSafeUrl,
        validate: validate,
        toPlain: toPlain,
        toDelta: toDelta,
        fromDelta: fromDelta,
        normalize: normalize,
        parseImage: parseImage,
        serializeImage: serializeImage,
    };

    if (typeof module !== 'undefined' && module.exports) module.exports = api;
    if (typeof window === 'undefined') return;
    root.CnetpRichText = api;

    // ==========================================================
    // Pont éditeur Quill ↔ <textarea> source (PC uniquement)
    // ==========================================================
    var nativeValue = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value');

    function el(tag, className, html) {
        var node = document.createElement(tag);
        if (className) node.className = className;
        if (html !== undefined) node.innerHTML = html;
        return node;
    }

    var BUTTON = 'cnetp-rt-btn';
    var TOOLBAR_HTML = ''
        + '<select data-rt="block" title="Style de paragraphe" class="cnetp-rt-select">'
        + '<option value="p">Paragraphe</option><option value="1">Titre 1</option>'
        + '<option value="2">Titre 2</option><option value="3">Titre 3</option>'
        + '<option value="quote">Citation</option></select>'
        + '<select data-rt="size" title="Taille du texte" class="cnetp-rt-select">'
        + '<option value="">Normal</option><option value="small">Petit</option>'
        + '<option value="large">Grand</option><option value="huge">Très grand</option></select>'
        + '<span class="cnetp-rt-sep"></span>'
        + '<button type="button" data-rt="bold" title="Gras (Ctrl+B)" class="' + BUTTON + '"><b>G</b></button>'
        + '<button type="button" data-rt="italic" title="Italique (Ctrl+I)" class="' + BUTTON + '"><i>I</i></button>'
        + '<button type="button" data-rt="underline" title="Souligné (Ctrl+U)" class="' + BUTTON + '"><u>S</u></button>'
        + '<select data-rt="color" title="Couleur du texte" class="cnetp-rt-select">'
        + '<option value="">Couleur auto</option><option value="#0095c9">Bleu CNE-ITP</option>'
        + '<option value="#db3832">Rouge</option><option value="#0a2540">Bleu nuit</option></select>'
        + '<button type="button" data-rt="background" title="Surligner en jaune" class="' + BUTTON + '">'
        + '<span class="cnetp-rt-mark">ab</span></button>'
        + '<span class="cnetp-rt-sep"></span>'
        + '<button type="button" data-rt="bullet" title="Liste à puces" class="' + BUTTON + '">• ≡</button>'
        + '<button type="button" data-rt="ordered" title="Liste numérotée" class="' + BUTTON + '">1. ≡</button>'
        + '<button type="button" data-rt="blockquote" title="Citation" class="' + BUTTON + '">❝</button>'
        + '<button type="button" data-rt="table" title="Insérer un tableau" aria-label="Insérer un tableau" aria-haspopup="dialog" class="' + BUTTON + ' cnetp-rt-icon-only"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 3v18M15 3v18"/></svg></button>'
        + '<span class="cnetp-rt-table-controls" data-table-controls aria-label="Actions sur les lignes et colonnes du tableau">'
        + '<button type="button" data-rt="table-add-row" title="Ajouter une ligne sous la cellule" aria-label="Ajouter une ligne sous la cellule" class="' + BUTTON + ' cnetp-rt-icon-only"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4h18v13H3zM3 9h18M9 4v13M15 4v13M12 20v-4m-2 2h4"/></svg></button>'
        + '<button type="button" data-rt="table-add-column" title="Ajouter une colonne à droite" aria-label="Ajouter une colonne à droite" class="' + BUTTON + ' cnetp-rt-icon-only"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4h14v13H3zM8 4v13M13 4v13M20 10v4m-2-2h4"/></svg></button>'
        + '<button type="button" data-rt="table-delete-row" title="Supprimer la ligne actuelle" aria-label="Supprimer la ligne actuelle" class="' + BUTTON + ' cnetp-rt-icon-only cnetp-rt-danger"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4h18v15H3zM3 9h18M9 4v15M15 4v15M10 14h4"/></svg></button>'
        + '<button type="button" data-rt="table-delete-column" title="Supprimer la colonne actuelle" aria-label="Supprimer la colonne actuelle" class="' + BUTTON + ' cnetp-rt-icon-only cnetp-rt-danger"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4h18v15H3zM8 4v15M20 10v4m-6-3v2"/></svg></button>'
        + '</span>'
        + '<button type="button" data-rt="link" title="Lien (Ctrl+K)" class="' + BUTTON + '">🔗</button>'
        + '<button type="button" data-rt="image" title="Insérer une image (ou coller avec Ctrl+V)" class="' + BUTTON + '"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="m21 15-5-5L5 21"/></svg> Image</button>'
        + '<button type="button" data-rt="math" title="Caractères mathématiques" aria-label="Caractères mathématiques" aria-haspopup="dialog" class="' + BUTTON + '"><span aria-hidden="true" class="cnetp-math-toolbar-icon">∬</span> Maths</button>'
        + '<span class="cnetp-rt-sep"></span>'
        + '<button type="button" data-rt="clean" title="Effacer la mise en forme" class="' + BUTTON + '">⌫ Effacer</button>';

    var MINI_HTML = ''
        + '<button type="button" data-rt="bold" title="Gras" class="' + BUTTON + '"><b>G</b></button>'
        + '<button type="button" data-rt="italic" title="Italique" class="' + BUTTON + '"><i>I</i></button>'
        + '<button type="button" data-rt="underline" title="Souligné" class="' + BUTTON + '"><u>S</u></button>'
        + '<button type="button" data-rt="background" title="Surligner" class="' + BUTTON + '"><span class="cnetp-rt-mark">ab</span></button>'
        + '<button type="button" data-rt="link" title="Lien" class="' + BUTTON + '">🔗</button>'
        + '<button type="button" data-rt="note" title="Ajouter une note technique" class="' + BUTTON + '">Note tech</button>'
        + '<button type="button" data-rt="share" title="Partager l’extrait" class="' + BUTTON + '">Partager</button>';

    /**
     * Monte Quill à la place de [textarea], qui reste la source Markdown
     * (lue/écrite par le reste de /app/ via `.value`).
     * options: { formatFor(value) → 'md'|'plain', onChange(md), onSelect(plain),
     *            onFocus(), onShare(plain, anchor), onNote(plain, anchor) }
     */
    function mount(textarea, options) {
        if (!root.Quill || !textarea || textarea.__cnetpRich) return null;
        options = options || {};
        var wrapper = el('div', 'cnetp-rt');
        var toolbar = el('div', 'cnetp-rt-toolbar', TOOLBAR_HTML);
        var host = el('div', 'cnetp-rt-editor');
        var mini = el('div', 'cnetp-rt-mini hidden', MINI_HTML);
        var linkBox = el('form', 'cnetp-rt-link hidden',
            '<label>Adresse du lien<input type="url" name="url" placeholder="https://…" autocomplete="off"></label>'
            + '<p class="cnetp-rt-error hidden">Adresse invalide : utilisez http://, https:// ou mailto:.</p>'
            + '<div class="cnetp-rt-link-actions">'
            + '<button type="button" data-link="remove" class="' + BUTTON + '">Retirer</button>'
            + '<button type="button" data-link="cancel" class="' + BUTTON + '">Annuler</button>'
            + '<button type="submit" class="' + BUTTON + ' cnetp-rt-primary">Appliquer</button></div>');
        var tableDialog = el('dialog', 'cnetp-rt-table-dialog',
            '<form method="dialog" class="cnetp-rt-table-form">'
            + '<div class="cnetp-rt-table-heading"><span class="cnetp-rt-table-icon" aria-hidden="true">▦</span><div><h2 id="cnetp-table-title">Insérer un tableau</h2><p id="cnetp-table-description">Choisissez sa taille. Vous pourrez remplir les cellules dans le document.</p></div>'
            + '<button type="button" data-table-close class="cnetp-rt-btn" aria-label="Fermer">×</button></div>'
            + '<div class="cnetp-rt-table-fields"><label>Nombre de lignes<select name="rows" class="cnetp-rt-select"></select></label><label>Nombre de colonnes<select name="columns" class="cnetp-rt-select"></select></label></div>'
            + '<p class="cnetp-rt-table-preview" data-table-preview aria-live="polite"></p>'
            + '<div class="cnetp-rt-table-actions"><button type="button" data-table-cancel class="cnetp-rt-btn">Annuler</button><button type="button" data-table-insert class="cnetp-rt-btn cnetp-rt-primary">Insérer le tableau</button></div></form>');
        var tableOpener = null;
        var dialogPrefix = 'cnetp-table-' + Math.random().toString(36).slice(2, 9);
        tableDialog.querySelector('#cnetp-table-title').id = dialogPrefix + '-title';
        tableDialog.querySelector('#cnetp-table-description').id = dialogPrefix + '-description';
        tableDialog.setAttribute('aria-labelledby', dialogPrefix + '-title');
        tableDialog.setAttribute('aria-describedby', dialogPrefix + '-description');
        tableDialog.querySelectorAll('select').forEach(function (select) {
            var limit = select.name === 'rows' ? 20 : 12;
            for (var value = 1; value <= limit; value++) {
                var option = document.createElement('option');
                option.value = String(value);
                option.textContent = value + (value === 1 ? (select.name === 'rows' ? ' ligne' : ' colonne') : (select.name === 'rows' ? ' lignes' : ' colonnes'));
                if (value === 3) option.selected = true;
                select.appendChild(option);
            }
        });
        tableDialog.querySelector('[data-table-preview]').textContent = '3 lignes × 3 colonnes';
        wrapper.appendChild(toolbar);
        wrapper.appendChild(host);
        wrapper.appendChild(mini);
        wrapper.appendChild(linkBox);
        wrapper.appendChild(tableDialog);
        textarea.parentNode.insertBefore(wrapper, textarea);
        textarea.style.display = 'none';
        textarea.__cnetpRich = true;

        if (root.CnetpEditorImages) root.CnetpEditorImages.register(root.Quill);
        var quill = new root.Quill(host, {
            placeholder: textarea.getAttribute('placeholder') || '',
            formats: ['header', 'bold', 'italic', 'underline', 'list', 'blockquote', 'table',
                'link', 'size', 'color', 'background', 'script', 'cnetpImage'],
            modules: {
                history: { userOnly: true },
                table: true,
                keyboard: {
                    bindings: {
                        cnetpLink: { key: 'K', shortKey: true, handler: function () { openLink(); return false; } },
                    },
                },
            },
        });
        var loading = false;
        var savedRange = null;

        function source() { return fromDelta(quill.getContents().ops); }
        function plainText() { return quill.getText().replace(/\n$/, ''); }

        function load(value, format) {
            loading = true;
            try {
                quill.setContents(toDelta(value || '', format || FORMAT_MD), 'silent');
                quill.history.clear();
            } finally {
                loading = false;
            }
            nativeValue.set.call(textarea, source());
        }

        // Toute écriture de `.value` par le code existant recharge l'éditeur.
        Object.defineProperty(textarea, 'value', {
            configurable: true,
            get: function () { return nativeValue.get.call(textarea); },
            set: function (value) {
                var format = options.formatFor ? options.formatFor(value) : FORMAT_MD;
                load(value, format);
                refreshToolbar();
            },
        });

        quill.on('text-change', function () {
            if (loading || wrapper.dataset.uploading === 'true') return;
            nativeValue.set.call(textarea, source());
            if (options.onChange) options.onChange(textarea.value);
        });

        function refreshToolbar() {
            var range = quill.getSelection();
            var format = range ? quill.getFormat(range) : {};
            toolbar.querySelectorAll('[data-table-controls] button').forEach(function (button) {
                button.disabled = !format.table;
                button.setAttribute('aria-disabled', format.table ? 'false' : 'true');
            });
            toolbar.querySelectorAll('button[data-rt]').forEach(function (button) {
                var name = button.dataset.rt;
                var active = name === 'bullet' ? format.list === 'bullet'
                    : name === 'ordered' ? format.list === 'ordered'
                    : name === 'background' ? normalizeColor(format.background) === HIGHLIGHT
                    : name === 'link' ? !!format.link
                    : !!format[name];
                button.classList.toggle('is-active', active);
                button.setAttribute('aria-pressed', active ? 'true' : 'false');
            });
            toolbar.querySelector('[data-rt="block"]').value = format.header
                ? String(format.header) : (format.blockquote ? 'quote' : 'p');
            toolbar.querySelector('[data-rt="size"]').value = format.size || '';
            var color = normalizeColor(format.color);
            toolbar.querySelector('[data-rt="color"]').value = keyOf(COLORS, color) ? color : '';
        }

        function positionMini(range) {
            if (!range || !range.length) {
                mini.classList.add('hidden');
                return;
            }
            var bounds = quill.getBounds(range.index, range.length);
            mini.querySelector('[data-rt="note"]').hidden = !options.onNote || (options.canNote && !options.canNote());
            mini.querySelector('[data-rt="share"]').hidden = !options.onShare;
            var top = host.offsetTop + bounds.top - 44;
            mini.style.top = Math.max(top, host.offsetTop) + 'px';
            mini.style.left = Math.max(8, host.offsetLeft + bounds.left) + 'px';
            mini.classList.remove('hidden');
        }

        quill.on('selection-change', function (range, oldRange) {
            if (range) {
                savedRange = range;
                if (!oldRange && options.onFocus) options.onFocus();
                if (range.length && options.onSelect) {
                    var text = quill.getText(range.index, range.length).trim();
                    if (text) options.onSelect(text);
                }
            }
            refreshToolbar();
            positionMini(range);
        });
        // Une norme en lecture seule reste sélectionnable et annotable.
        document.addEventListener('selectionchange', function () {
            if (quill.isEnabled() || !wrapper.isConnected) return;
            var selection = document.getSelection();
            if (!selection?.rangeCount || !quill.root.contains(selection.anchorNode) || !quill.root.contains(selection.focusNode)) return;
            var range = quill.getSelection();
            if (range) { savedRange = range; positionMini(range); }
        });
        var boundsFrame = null;
        function alignMathBounds() {
            if (boundsFrame !== null) return;
            boundsFrame = root.requestAnimationFrame(function () {
                boundsFrame = null;
                if (root.CnetpMathSymbols) root.CnetpMathSymbols.alignScripts(quill.root);
            });
        }
        quill.on('editor-change', function (type) {
            if (type === 'text-change') { refreshToolbar(); alignMathBounds(); }
        });
        if (document.fonts) document.fonts.ready.then(alignMathBounds);

        function currentRange() {
            return quill.getSelection(true) || savedRange || { index: quill.getLength(), length: 0 };
        }

        function toggle(name, value) {
            var range = currentRange();
            var format = quill.getFormat(range);
            quill.format(name, format[name] === value ? false : value, 'user');
        }

        function setBlock(value) {
            currentRange();
            quill.format('header', false, 'user');
            quill.format('blockquote', false, 'user');
            if (value === 'quote') {
                quill.format('list', false, 'user');
                quill.format('blockquote', true, 'user');
            } else if (value !== 'p') {
                quill.format('header', Number(value), 'user');
            }
        }

        function openLink() {
            var range = currentRange();
            savedRange = range;
            var current = quill.getFormat(range).link;
            linkBox.url.value = current || 'https://';
            linkBox.querySelector('[data-link="remove"]').classList.toggle('hidden', !current);
            linkBox.querySelector('.cnetp-rt-error').classList.add('hidden');
            linkBox.classList.remove('hidden');
            linkBox.url.focus();
            linkBox.url.select();
        }

        function closeLink() {
            linkBox.classList.add('hidden');
            quill.setSelection(savedRange, 'silent');
        }

        linkBox.addEventListener('submit', function (event) {
            event.preventDefault();
            var url = linkBox.url.value.trim();
            if (!isSafeUrl(url)) {
                linkBox.querySelector('.cnetp-rt-error').classList.remove('hidden');
                return;
            }
            closeLink();
            if (savedRange && savedRange.length) quill.formatText(savedRange, 'link', url, 'user');
            else if (savedRange) {
                quill.insertText(savedRange.index, url, { link: url }, 'user');
            }
        });
        linkBox.addEventListener('click', function (event) {
            var action = event.target.closest('[data-link]');
            if (!action) return;
            closeLink();
            if (action.dataset.link === 'remove' && savedRange) {
                var length = savedRange.length;
                if (!length) {
                    // Sélection vide : retirer le lien du mot sous le curseur.
                    var leaf = quill.getLeaf(savedRange.index);
                    if (leaf && leaf[0]) {
                        var blot = leaf[0];
                        quill.formatText(quill.getIndex(blot), blot.length(), 'link', false, 'user');
                    }
                    return;
                }
                quill.formatText(savedRange, 'link', false, 'user');
            }
        });
        linkBox.url.addEventListener('keydown', function (event) {
            if (event.key === 'Escape') closeLink();
        });

        function handle(event) {
            var target = event.target.closest('[data-rt]');
            if (!target || target.tagName === 'SELECT') return;
            event.preventDefault();
            var name = target.dataset.rt;
            if (!quill.isEnabled() && name !== 'note' && name !== 'share') return;
            if (name === 'math') {
                if (mathTools) mathTools.open(currentRange());
            } else if (name === 'table') {
                savedRange = currentRange();
                tableOpener = target;
                tableDialog.showModal();
                tableDialog.querySelector('[name="rows"]').focus();
            } else if (name.indexOf('table-') === 0) {
                currentRange();
                var tableModule = quill.getModule('table');
                var tableActions = {
                    'table-add-row': 'insertRowBelow',
                    'table-add-column': 'insertColumnRight',
                    'table-delete-row': 'deleteRow',
                    'table-delete-column': 'deleteColumn',
                };
                if (tableModule && typeof tableModule[tableActions[name]] === 'function') {
                    tableModule[tableActions[name]]();
                    quill.focus({ preventScroll: true });
                }
            } else if (name === 'image') {
                if (imageTools) imageTools.pick();
            } else if (name === 'bullet' || name === 'ordered') {
                currentRange();
                if (quill.getFormat().list !== name) quill.format('blockquote', false, 'user');
                toggle('list', name);
            } else if (name === 'blockquote') {
                setBlock(quill.getFormat(currentRange()).blockquote ? 'p' : 'quote');
            } else if (name === 'background') {
                var format = quill.getFormat(currentRange());
                quill.format('background', normalizeColor(format.background) === HIGHLIGHT ? false : HIGHLIGHT, 'user');
            } else if (name === 'link') {
                openLink();
            } else if (name === 'clean') {
                var range = currentRange();
                ['bold', 'italic', 'underline', 'size', 'color', 'background', 'link', 'script'].forEach(function (key) {
                    quill.formatText(range, key, false, 'user');
                });
            } else if (name === 'share') {
                var selection = savedRange;
                if (selection && selection.length && options.onShare) {
                    options.onShare(quill.getText(selection.index, selection.length).trim(), selection);
                }
            } else if (name === 'note') {
                if (options.canNote && !options.canNote()) return;
                var selection = savedRange;
                if (selection && selection.length && options.onNote) {
                    options.onNote(quill.getText(selection.index, selection.length), selection);
                }
            } else {
                toggle(name, true);
            }
            refreshToolbar();
        }
        // mousedown évite de perdre la sélection avant l'action.
        toolbar.addEventListener('mousedown', function (event) {
            if (event.target.closest('button[data-rt]')) event.preventDefault();
        });
        mini.addEventListener('mousedown', function (event) { event.preventDefault(); });
        toolbar.addEventListener('click', handle);
        tableDialog.querySelectorAll('[data-table-close], [data-table-cancel]').forEach(function (button) {
            button.addEventListener('click', function () { tableDialog.close(); });
        });
        tableDialog.addEventListener('keydown', function (event) {
            if (event.key === 'Escape') {
                event.preventDefault();
                event.stopPropagation();
                tableDialog.close();
                tableOpener?.focus({ preventScroll: true });
            }
        }, true);
        tableDialog.addEventListener('click', function (event) {
            if (event.target === tableDialog) tableDialog.close();
        });
        tableDialog.querySelectorAll('select').forEach(function (select) {
            select.addEventListener('change', function () {
                var rows = Number(tableDialog.querySelector('[name="rows"]').value);
                var columns = Number(tableDialog.querySelector('[name="columns"]').value);
                tableDialog.querySelector('[data-table-preview]').textContent = rows + (rows > 1 ? ' lignes' : ' ligne') + ' × ' + columns + (columns > 1 ? ' colonnes' : ' colonne');
            });
        });
        tableDialog.querySelector('[data-table-insert]').addEventListener('click', function () {
            var rows = Number(tableDialog.querySelector('[name="rows"]').value);
            var columns = Number(tableDialog.querySelector('[name="columns"]').value);
            var range = savedRange || { index: quill.getLength(), length: 0 };
            tableDialog.close();
            if (range.length) quill.deleteText(range.index, range.length, 'user');
            quill.setSelection(range.index, 0, 'silent');
            var tableModule = quill.getModule('table');
            if (!tableModule || typeof tableModule.insertTable !== 'function') {
                root.alert('L’insertion de tableaux n’est pas disponible dans cet éditeur.');
                return;
            }
            tableModule.insertTable(rows, columns);
            quill.focus({ preventScroll: true });
        });
        mini.addEventListener('click', handle);
        toolbar.addEventListener('change', function (event) {
            if (!quill.isEnabled()) return;
            var name = event.target.dataset.rt;
            currentRange();
            if (name === 'block') setBlock(event.target.value);
            else if (name === 'size') quill.format('size', event.target.value || false, 'user');
            else if (name === 'color') quill.format('color', event.target.value || false, 'user');
            refreshToolbar();
        });

        // Les liens s'ouvrent dans un nouvel onglet, après confirmation.
        host.addEventListener('click', function (event) {
            var anchor = event.target.closest('a[href]');
            if (!anchor || !(event.ctrlKey || event.metaKey)) return;
            event.preventDefault();
            var href = anchor.getAttribute('href');
            if (isSafeUrl(href) && root.confirm('Ouvrir ce lien dans un nouvel onglet ?\n' + href)) {
                root.open(href, '_blank', 'noopener');
            }
        });

        var mathTools = root.CnetpMathSymbols ? root.CnetpMathSymbols.attach(quill, {
            button: toolbar.querySelector('[data-rt="math"]'),
            documentId: options.imageDocumentId,
        }) : null;

        var imageTools = root.CnetpEditorImages ? root.CnetpEditorImages.attach({
            quill: quill, wrapper: wrapper, host: host, options: options,
            changed: function () {
                if (wrapper.dataset.uploading !== 'true') {
                    nativeValue.set.call(textarea, source());
                    if (options.onChange) options.onChange(textarea.value);
                }
            },
        }) : null;

        load(nativeValue.get.call(textarea), options.formatFor ? options.formatFor(nativeValue.get.call(textarea)) : FORMAT_MD);
        refreshToolbar();

        var editor = {
            quill: quill,
            source: source,
            plainText: plainText,
            hasPendingImages: function () { return wrapper.dataset.uploading === 'true'; },
            load: load,
            setReadOnly: function (readOnly) {
                quill.enable(!readOnly);
                if (imageTools) imageTools.close();
                if (readOnly && mathTools) mathTools.close();
                wrapper.classList.toggle('is-readonly', !!readOnly);
            },
        };
        textarea.__cnetpEditor = editor;
        return editor;
    }

    api.mount = mount;
})(typeof window !== 'undefined' ? window : globalThis);
