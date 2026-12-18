/* Poste 6 : affichage des opérations confirmées par le serveur. */
document.addEventListener('DOMContentLoaded', () => {
    'use strict';
    const root = document.querySelector('[data-post6-admin]');
    if (!root) return;
    const workspace = root.closest('[data-reception-workspace]');
    const reading = window.ctcReading;
    const find = selector => root.querySelector(selector);
    const form = find('[data-admin-reception-form]');
    const panel = find('[data-admin-panel="reception"]');
    const pvForm = find('[data-admin-pv-form]');
    const field = name => form.elements.namedItem(name);
    const labels = { PROJECT: 'Projet de norme', VOTE: 'Preuve du vote / PV', REPORT: 'Rapport de revue de SC' };
    const editableFields = ['sc_id', 'group_id', 'sender_id', 'vote_date', 'vote_percentage'];
    let catalogue = null;
    let catalogueRequest = null;
    let meetingsReady = false;
    let meetingsRequest = null;
    let current = null;
    let initial = '';
    let receptionBusy = false;
    let meetings = [];

    function node(tag, text, className) {
        const element = document.createElement(tag);
        if (text !== undefined) element.textContent = text;
        if (className) element.className = className;
        return element;
    }

    function tell(text, error = false, target = '[data-admin-message]') {
        const message = workspace.querySelector(target);
        message.textContent = text;
        message.classList.toggle('has-error', error);
        message.setAttribute('role', error ? 'alert' : 'status');
    }

    async function api(url, options = {}) {
        const headers = {
            'X-CSRFToken': getCookie('csrftoken'),
            ...(options.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }),
        };
        const response = await window.fetchWithTimeout('/api/v1/st/' + url, { ...options, headers }, 20000);
        const data = await response.json().catch(() => ({}));
        if (!response.ok) {
            const fields = Object.values(data).flat().filter(value => typeof value === 'string');
            throw new Error(fields.join(' ') || 'Opération refusée.');
        }
        return data;
    }

    async function busy(button, run, target = '[data-admin-message]') {
        if (button.disabled) return;
        button.disabled = true;
        button.setAttribute('aria-busy', 'true');
        try {
            await run();
        } catch (error) {
            tell(error.message, true, target);
        } finally {
            button.disabled = button.dataset.locked === 'true';
            button.removeAttribute('aria-busy');
        }
    }

    function runReception(button, target, run) {
        if (receptionBusy) return;
        return busy(button, async () => {
            receptionBusy = true;
            tell('', false, target);
            try { await run(); } finally { receptionBusy = false; }
        }, target);
    }

    function tab(name) {
        const target = find(`[data-admin-panel="${name}"]`);
        const zoom = reading.current();
        if (zoom && root.contains(zoom) && !zoom.contains(target) && !target.contains(zoom)) reading.closeAll();
        root.querySelectorAll('[data-admin-panel]').forEach(item => { item.hidden = item !== target; });
        root.querySelectorAll('[data-admin-tab]').forEach(button => {
            const active = button.dataset.adminTab === name;
            button.classList.toggle('is-selected', active);
            button.setAttribute('aria-pressed', String(active));
        });
        return target;
    }

    function options(select, rows, value, label) {
        select.replaceChildren(new Option('Sélectionner…', ''));
        rows.forEach(row => select.add(new Option(label(row), row[value])));
    }

    function dependent() {
        const sc = Number(field('sc_id').value);
        options(field('group_id'), (catalogue?.groups || []).filter(group => group.sc_id === sc),
            'id', group => group.code + ' · ' + group.name);
        const senders = new Map((catalogue?.senders || []).filter(sender => sender.sc_id === sc).map(sender => [sender.id, sender]));
        options(field('sender_id'), [...senders.values()], 'id', sender => sender.name);
    }

    function formValues() {
        return {
            process_id: Number(field('process_id').value),
            ...Object.fromEntries(editableFields.filter(name => field(name).value !== '').map(name => [name, field(name).value])),
            observations: field('observations').value,
            verified: field('verified').checked,
            anomaly: field('anomaly').checked,
            revision: Number(field('revision').value),
        };
    }

    function confirmSwitch() {
        return current?.state === 'ENREGISTREE' || (
            !field('piece_file').value && JSON.stringify(formValues()) === initial
        ) || window.confirm('Les modifications non enregistrées de cette fiche seront perdues. Continuer ?');
    }

    function documentLink(url, label) {
        const link = node('a', label, 'rx-secondary');
        link.href = url;
        link.target = '_blank';
        link.rel = 'noopener';
        link.dataset.rxDocument = label;
        return link;
    }

    function receiptLink(reception) {
        const link = documentLink(`/api/v1/st/receptions/${reception.id}/acknowledgement/`, 'Ouvrir l’accusé PDF');
        link.dataset.rxPreview = 'receipt';
        return link;
    }

    function readiness() {
        const missing = [];
        const pieces = current?.pieces || [];
        if (!['process_id', 'sc_id', 'group_id', 'sender_id'].every(name => field(name).value)) missing.push('compléter l’identification');
        if (!field('vote_date').value || Number(field('vote_percentage').value) <= 75 || !field('vote_percentage').validity.valid) {
            missing.push('indiquer la date et un vote favorable supérieur à 75 %');
        }
        if (!field('verified').checked) missing.push('confirmer le contrôle administratif');
        if (field('anomaly').checked) missing.push('corriger l’anomalie');
        if (!pieces.some(piece => piece.kind === 'PROJECT')) missing.push('joindre le projet de norme');
        if (!pieces.some(piece => piece.kind === 'VOTE')) missing.push('joindre la preuve du vote');
        const check = find('[data-register-check]');
        check.hidden = current?.state === 'ENREGISTREE';
        check.textContent = missing.length ? 'Avant d’enregistrer : ' + missing.join(' · ') + '.' : 'Contrôles et pièces renseignés. Le serveur vérifiera la réception à l’enregistrement.';
        return missing;
    }

    function renderReception(reception) {
        current = reception;
        const done = reception?.state === 'ENREGISTREE';
        const canUpload = !done || reception.can_attach_report;
        field('id').value = reception?.id || '';
        field('revision').value = reception?.revision || 0;
        field('process_id').disabled = Boolean(reception);
        panel.querySelectorAll('[data-reception-fields]').forEach(item => { item.hidden = done; });
        panel.querySelectorAll('[data-piece-upload]').forEach(item => { item.hidden = !canUpload; });
        for (const option of field('piece_kind').options) {
            option.disabled = done && option.value !== 'REPORT';
        }
        if (done) field('piece_kind').value = 'REPORT';
        find('[data-new-reception-note]').hidden = Boolean(reception);
        const title = find('[data-reception-title]');
        title.textContent = done ? 'Réception enregistrée' : reception ? 'Reprendre la réception' : 'Nouvelle réception normative';
        const context = find('[data-reception-context]');
        context.hidden = !reception;
        context.textContent = reception ? `${reception.norme} · ${reception.title} · ${reception.reference}` : '';
        const pieces = reception?.pieces || [];
        const list = find('[data-reception-pieces]');
        list.replaceChildren();
        for (const piece of pieces) {
            const item = node('li');
            const details = node('details');
            details.append(node('summary', 'Empreinte du fichier'), node('small', 'SHA256 ' + piece.sha256));
            item.append(documentLink(`/api/v1/st/receptions/${reception.id}/piece/${piece.id}/?inline=1`,
                labels[piece.kind] + ' · ' + piece.name), details);
            list.append(item);
        }
        const checklist = find('[data-piece-checklist]');
        checklist.replaceChildren();
        for (const [kind, label] of Object.entries(labels)) {
            const attached = pieces.some(piece => piece.kind === kind) || (kind === 'REPORT' && reception?.report_received);
            let status = 'Obligatoire · manquante';
            if (kind === 'REPORT') status = done ? 'Attendu' : 'Peut être joint après la réception';
            if (attached) status = kind === 'REPORT' ? 'Joint' : 'Jointe';
            const item = node('li');
            item.append(node('strong', label), node('span', status, attached ? 'rx-file-ready' : ''));
            checklist.append(item);
        }
        const outcome = find('[data-reception-outcome]');
        outcome.replaceChildren();
        outcome.hidden = !done;
        if (done) {
            outcome.append(receiptLink(reception));
            if (canUpload) outcome.append(node('p', 'Rapport de revue de SC attendu. Vous pouvez le joindre dans cette fiche.'));
        }
        readiness();
    }

    function hydrate(reception, process = '') {
        form.reset();
        field('process_id').value = reception ? String(reception.process_id) : String(process);
        for (const name of editableFields) {
            if (name === 'group_id' || name === 'sender_id') continue;
            field(name).value = reception?.[name] ?? '';
        }
        field('observations').value = reception?.observations || '';
        dependent();
        field('group_id').value = reception?.group_id ?? '';
        field('sender_id').value = reception?.sender_id ?? '';
        field('verified').checked = Boolean(reception?.verified);
        field('anomaly').checked = reception?.state === 'ANOMALIE';
        tell('', false, '[data-reception-message]');
        tell('', false, '[data-piece-message]');
        renderReception(reception);
        initial = JSON.stringify(formValues());
    }

    function ensureCatalogue() {
        if (catalogue) return Promise.resolve();
        if (!catalogueRequest) {
            catalogueRequest = api('receptions/catalogue/').then(data => {
                catalogue = data;
                field('vote_date').max = data.today;
                options(field('process_id'), data.processes, 'id', process => process.norme__reference_number + ' · ' + process.norme__title);
                options(field('sc_id'), data.scs, 'id', sc => sc.code + ' · ' + sc.name);
                hydrate(null);
            }).finally(() => { catalogueRequest = null; });
        }
        return catalogueRequest;
    }

    async function openReception(button, id, process, reportOnly = false, justRegistered = false) {
        return runReception(button, '[data-file-open-message]', async () => {
            await ensureCatalogue();
            if (!justRegistered && !confirmSwitch()) return;
            const reception = id ? await api(`receptions/${id}/`) : null;
            hydrate(reception, process);
            tab('reception');
            tell('', false, '[data-file-open-message]');
            if (justRegistered) tell('Réception enregistrée. L’accusé est disponible.', false, '[data-reception-message]');
            if (!reading.current()?.contains(panel)) reading.open(panel, 'Fiche de réception', button);
            if (reportOnly) field('piece_file').focus();
        });
    }

    async function save() {
        if (!field('process_id').value) throw new Error('Choisissez le dossier transmis.');
        const reception = await api(current ? `receptions/${current.id}/revise/` : 'receptions/', {
            method: 'POST', body: JSON.stringify(formValues()),
        });
        renderReception(reception);
        initial = JSON.stringify(formValues());
        return reception;
    }

    field('sc_id').addEventListener('change', dependent);
    form.addEventListener('input', readiness);
    form.addEventListener('change', readiness);
    form.addEventListener('submit', event => event.preventDefault());
    find('[data-save-reception]').addEventListener('click', event => runReception(event.currentTarget, '[data-reception-message]', async () => {
        const reception = await save();
        const status = reception.state === 'ANOMALIE' ? 'Anomalie enregistrée.' : 'Brouillon enregistré.';
        tell(reception.reference + ' · ' + status, false, '[data-reception-message]');
    }));
    find('[data-new-reception]').addEventListener('click', () => {
        if (!receptionBusy && confirmSwitch()) hydrate(null);
    });
    find('[data-upload-piece]').addEventListener('click', event => runReception(event.currentTarget, '[data-piece-message]', async () => {
        const file = field('piece_file').files[0];
        if (!file) throw new Error('Choisissez un fichier.');
        const kind = field('piece_kind').value;
        if (!current) await save();
        const data = new FormData();
        data.append('kind', kind);
        data.append('file', file);
        const reception = await api(`receptions/${current.id}/pieces/`, { method: 'POST', body: data });
        field('piece_file').value = '';
        renderReception(reception);
        if (kind === 'REPORT' && reception.state === 'ENREGISTREE') {
            workspace.querySelectorAll(`[data-open-reception="${reception.id}"][data-report-only]`).forEach(button => { button.hidden = true; });
        }
        tell(labels[kind] + ' rattachée au dossier.', false, '[data-piece-message]');
    }));
    find('[data-register-reception]').addEventListener('click', event => runReception(event.currentTarget, '[data-reception-message]', async () => {
        const missing = readiness();
        if (missing.length) throw new Error('Complétez les éléments indiqués au-dessus pour enregistrer cette réception.');
        const draft = await save();
        const result = await api(`receptions/${draft.id}/register/`, {
            method: 'POST', body: JSON.stringify({ revision: draft.revision }),
        });
        sessionStorage.setItem('post6-reception-result', String(result.id));
        window.location.reload();
    }));

    function loadHistory(button, reception) {
        const history = node('section', undefined, 'rx-history');
        const status = node('p', 'Chargement de l’historique…', 'rx-admin-message');
        status.setAttribute('role', 'status');
        history.append(status);
        reading.open(history, 'Historique · ' + reception.reference, button, button.closest('dialog[open]') || root);
        const events = {
            draft_saved: 'Brouillon enregistré', piece_added: 'Pièce ajoutée', registered: 'Réception enregistrée',
            rectification: 'Rectification administrative',
        };
        api(`receptions/${reception.id}/history/`).then(result => {
            status.remove();
            if (!result.results.length) history.append(node('p', 'Aucun événement enregistré.'));
            const list = node('ol');
            for (const row of result.results) {
                const event = node('li');
                event.append(node('strong', events[row.changes.action] || row.changes.action || row.action),
                    node('time', new Date(row.timestamp).toLocaleString('fr')));
                if (row.changes.comment) event.append(node('p', row.changes.comment));
                list.append(event);
            }
            history.append(list);
        }).catch(error => {
            status.setAttribute('role', 'alert');
            status.classList.add('has-error');
            status.textContent = error.message;
        });
    }

    async function loadRegistry() {
        const [data, decisions] = await Promise.all([api('receptions/'), api('receptions/decisions/')]);
        const list = find('[data-admin-registry]');
        list.replaceChildren();
        for (const reception of data.results) {
            const card = node('article', undefined, 'rx-admin-record');
            const state = { BROUILLON: 'Brouillon', ANOMALIE: 'Anomalie', ENREGISTREE: 'Enregistrée' };
            card.append(node('h4', reception.reference + ' · ' + (state[reception.state] || reception.state)),
                node('p', reception.norme + ' · ' + reception.title));
            const open = node('button', 'Ouvrir la fiche', 'rx-secondary');
            open.type = 'button';
            open.dataset.openReception = reception.id;
            const history = node('button', 'Historique', 'rx-secondary');
            history.type = 'button';
            history.addEventListener('click', () => loadHistory(history, reception));
            card.append(open, history);
            if (reception.state === 'ENREGISTREE') {
                card.append(receiptLink(reception));
                if (reception.can_attach_report) {
                    const report = node('button', 'Joindre le rapport de SC', 'rx-secondary');
                    report.type = 'button';
                    report.dataset.openReception = reception.id;
                    report.dataset.reportOnly = '';
                    card.append(report);
                }
                const rectify = node('button', 'Rectifier', 'rx-secondary');
                rectify.type = 'button';
                rectify.addEventListener('click', () => busy(rectify, async () => {
                    const comment = window.prompt('Motif de la rectification administrative. L’accusé original est conservé.');
                    if (!comment?.trim()) return;
                    const response = await api(`receptions/${reception.id}/rectify/`, { method: 'POST', body: JSON.stringify({ comment: comment.trim() }) });
                    tell(response.detail, false, '[data-registry-message]');
                }, '[data-registry-message]'));
                card.append(rectify);
            }
            list.append(card);
            reading.attach(card, 'Réception · ' + reception.reference);
        }
        if (!data.results.length) list.append(node('p', 'Aucune fiche dans le registre administratif.'));
        const target = find('[data-admin-decisions]');
        target.replaceChildren();
        for (const decision of decisions.results) {
            const card = node('article', undefined, 'rx-admin-record');
            card.append(node('h4', decision.reference + ' · ' + decision.source),
                node('p', decision.state + ' · ' + decision.author), node('p', decision.text));
            target.append(card);
            reading.attach(card, 'Décision · ' + decision.reference);
        }
        if (!decisions.results.length) target.append(node('p', 'Aucune décision accessible enregistrée.'));
    }

    function renderMeeting() {
        const meeting = meetings.find(item => item.meeting_id === Number(pvForm.elements.meeting_id.value));
        const locked = !meeting || meeting.state === 'A_VALIDER';
        pvForm.elements.content.readOnly = locked;
        for (const selector of ['[data-save-pv]', '[data-submit-pv]']) {
            const button = find(selector);
            button.disabled = locked;
            button.dataset.locked = String(locked);
        }
        pvForm.elements.revision.value = meeting?.revision || 0;
        pvForm.elements.content.value = meeting?.content || '';
        const decisions = find('[data-pv-decisions]');
        decisions.replaceChildren();
        find('[data-add-pv-decision]').hidden = locked;
        for (const decision of meeting?.decisions || []) appendPVDecision(decision, locked);
        const exports = find('[data-pv-exports]');
        exports.replaceChildren();
        const context = find('[data-meeting-context]');
        context.replaceChildren();
        if (!meeting) return;
        if (meeting.pv_id && meeting.revision) {
            const link = documentLink(`/api/v1/st/pv/${meeting.pv_id}/export/?revision=${meeting.revision}`, 'Ouvrir le PV de travail en PDF');
            const history = node('button', 'Historique du PV', 'rx-secondary');
            history.type = 'button';
            history.addEventListener('click', () => openPVHistory(meeting, history));
            exports.append(link, history);
        }
        const state = meeting.state === 'A_VALIDER' ? 'Version soumise' : meeting.revision ? 'Brouillon' : 'À préparer';
        context.append(node('p', 'Lieu : ' + (meeting.place || 'Non renseigné') + ' · PV : ' + state),
            node('p', 'Ordre du jour : ' + (meeting.agenda || 'Non renseigné')),
            node('p', 'Invités : ' + (meeting.participants.map(person => person.name + ' (' + person.role + ')').join(', ') || 'Aucun invité affiché')),
            node('p', 'Présences constatées : ' + (meeting.presences.map(person => person.name + ' · ' + person.status).join(', ') || 'Aucune présence renseignée')));
    }

    function appendPVDecision(decision = {}, locked = false) {
        const list = find('[data-pv-decisions]');
        const row = node('section', undefined, 'rx-pv-decision');
        if (decision.norme_id) row.dataset.normeId = decision.norme_id;
        for (const [key, label, type] of [
            ['text', 'Décision', 'textarea'], ['responsible', 'Responsable', 'text'], ['due_date', 'Échéance', 'date'],
        ]) {
            const group = node('label', label);
            const input = node(type === 'textarea' ? 'textarea' : 'input');
            if (type === 'textarea') input.rows = 2;
            else input.type = type;
            input.dataset.pvField = key;
            input.value = decision[key] ?? '';
            input.readOnly = locked;
            group.append(input);
            row.append(group);
        }
        if (!locked) {
            const remove = node('button', 'Retirer cette décision', 'rx-secondary');
            remove.type = 'button';
            remove.addEventListener('click', () => {
                row.remove();
                find('[data-add-pv-decision]').focus();
            });
            row.append(remove);
        }
        list.append(row);
        return row;
    }

    function collectPVDecisions() {
        const rows = find('[data-pv-decisions]').children;
        return [...rows].flatMap(row => {
            const [text, responsible, dueDate] = [...row.querySelectorAll('[data-pv-field]')].map(field => field.value.trim());
            if (!text && !responsible && !dueDate) return [];
            if (!text) {
                row.querySelector('[data-pv-field="text"]').focus();
                throw new Error('Renseignez le texte de la décision avant d’enregistrer le PV.');
            }
            return [{
                text,
                ...(responsible ? { responsible } : {}),
                ...(dueDate ? { due_date: dueDate } : {}),
                ...(row.dataset.normeId ? { norme_id: Number(row.dataset.normeId) } : {}),
            }];
        });
    }

    function openPVHistory(meeting, trigger) {
        const history = node('section', undefined, 'rx-history');
        const status = node('p', 'Chargement des versions…', 'rx-admin-message');
        status.setAttribute('role', 'status');
        history.append(status);
        reading.open(history, 'Historique du procès-verbal', trigger, trigger.closest('dialog[open]') || root);
        api(`pv/${meeting.pv_id}/`).then(result => {
            history.replaceChildren();
            if (!result.versions.length) history.append(node('p', 'Aucune version enregistrée.'));
            const list = node('ol');
            for (const version of result.versions) {
                const item = node('li');
                const heading = `Version ${version.number} · ${version.state === 'A_VALIDER' ? 'Soumise' : 'Brouillon'}`;
                item.append(node('strong', heading), node('time', new Date(version.created_at).toLocaleString('fr')), node('p', version.content));
                for (const decision of version.decisions) {
                    item.append(node('p', [decision.text, decision.responsible, decision.due_date].filter(Boolean).join(' · ')));
                }
                item.append(documentLink(`/api/v1/st/pv/${meeting.pv_id}/export/?revision=${version.number}`, 'Ouvrir le PDF · ' + heading));
                list.append(item);
            }
            history.append(list);
        }).catch(error => {
            status.setAttribute('role', 'alert');
            status.classList.add('has-error');
            status.textContent = error.message;
        });
    }

    async function loadMeetings() {
        const select = pvForm.elements.meeting_id;
        const selected = select.value;
        meetings = (await api('pv/')).results;
        meetingsReady = true;
        options(select, meetings, 'meeting_id', meeting => new Date(meeting.date).toLocaleDateString('fr') + ' · ' + meeting.title);
        select.value = selected;
        renderMeeting();
    }

    function ensureMeetings() {
        if (meetingsReady || meetingsRequest) return;
        tell('Chargement des réunions…', false, '[data-pv-message]');
        meetingsRequest = loadMeetings().then(() => tell('', false, '[data-pv-message]'))
            .catch(error => tell(error.message, true, '[data-pv-message]'))
            .finally(() => { meetingsRequest = null; });
    }

    function savePV(button, submit) {
        return busy(button, async () => {
            const values = pvForm.elements;
            const result = await api('pv/', { method: 'POST', body: JSON.stringify({
                meeting_id: Number(values.meeting_id.value),
                revision: Number(values.revision.value),
                content: values.content.value,
                decisions: collectPVDecisions(),
                submit,
            }) });
            values.revision.value = result.revision;
            tell(result.detail, false, '[data-pv-message]');
            await loadMeetings();
        }, '[data-pv-message]');
    }

    pvForm.elements.meeting_id.addEventListener('change', renderMeeting);
    find('[data-add-pv-decision]').addEventListener('click', () => {
        if (find('[data-pv-decisions]').children.length >= 50) {
            tell('Le PV peut contenir jusqu’à 50 décisions.', true, '[data-pv-message]');
            return;
        }
        appendPVDecision().querySelector('textarea').focus();
    });
    pvForm.addEventListener('submit', event => event.preventDefault());
    find('[data-save-pv]').addEventListener('click', event => savePV(event.currentTarget, false));
    find('[data-submit-pv]').addEventListener('click', event => savePV(event.currentTarget, true));
    workspace.addEventListener('click', event => {
        const open = event.target.closest('[data-start-process], [data-open-reception]');
        if (open) {
            openReception(open, open.dataset.openReception, open.dataset.startProcess, open.hasAttribute('data-report-only'));
            return;
        }
        const button = event.target.closest('[data-admin-tab], [data-admin-shortcut]');
        if (!button) return;
        const name = button.dataset.adminTab || button.dataset.adminShortcut;
        const target = tab(name);
        if (name === 'pv') {
            reading.open(target, 'Procès-verbal', button);
            ensureMeetings();
        }
        if (name === 'registry') loadRegistry().catch(error => tell(error.message, true, '[data-registry-message]'));
        if (name === 'reception') {
            reading.open(target, 'Fiche de réception', button);
            ensureCatalogue().catch(error => tell(error.message, true, '[data-reception-message]'));
        }
    });

    renderMeeting();
    loadRegistry().catch(error => tell(error.message, true, '[data-registry-message]'));
    const received = sessionStorage.getItem('post6-reception-result');
    if (received) {
        sessionStorage.removeItem('post6-reception-result');
        const trigger = find('[data-admin-tab="reception"]');
        openReception(trigger, received, null, false, true);
    }
});
