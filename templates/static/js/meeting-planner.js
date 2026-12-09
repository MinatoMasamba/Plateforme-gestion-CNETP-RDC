(function () {
    'use strict';
    function initPlanner(root) {
        if (root.dataset.ready) return;
        root.dataset.ready = 'true';
        const form = root.querySelector('[data-meeting-create]');
        const submit = root.querySelector('[data-meeting-submit]');
        const status = root.querySelector('[data-meeting-form-status]');
        const type = form.elements.type, mode = form.elements.mode;
        const timing = form.elements.timing, ctm = form.elements.ctm, group = form.elements.wg;
        const triggers = document.querySelectorAll('[data-meeting-open-planner]');
        let capabilities = null, pending = false;
        const localDate = date => new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
        form.elements.date.value = localDate(new Date(Date.now() + 86400000));
        function message(text, failed) {
            status.hidden = false;
            status.classList.remove('hidden');
            status.classList.toggle('text-red-700', !!failed);
            status.classList.toggle('dark:text-red-300', !!failed);
            status.classList.toggle('border-red-300', !!failed);
            status.textContent = text;
        }
        function options(select, values, placeholder) {
            const selected = select.value;
            select.replaceChildren(new Option(placeholder, ''));
            values.forEach(row => select.add(new Option(row.label || row.name, String(row.value || row.id))));
            if ([...select.options].some(option => option.value === selected)) select.value = selected;
        }
        function refresh() {
            if (!capabilities) return;
            root.querySelector('[data-meeting-ctm]').hidden = !['CTM', 'WG'].includes(type.value);
            root.querySelector('[data-meeting-wg]').hidden = type.value !== 'WG';
            ctm.required = type.value === 'CTM';
            group.required = type.value === 'WG';
            const allowed = new Set(capabilities.can_plan_ctm_ids.map(String));
            const committees = type.value === 'CTM' ? capabilities.ctms.filter(row => allowed.has(String(row.id))) : capabilities.ctms;
            options(ctm, committees, type.value === 'CTM' ? 'Choisir le comité' : 'Tous les comités autorisés');
            options(group, capabilities.workgroups.filter(row => !ctm.value || String(row.ctm_id) === ctm.value), 'Choisir le groupe');
            if (mode.value !== 'SALLE') timing.value = 'planned';
            root.querySelector('[data-meeting-timing]').hidden = mode.value !== 'SALLE';
            const immediate = timing.value === 'now' && mode.value === 'SALLE';
            root.querySelector('[data-meeting-date]').hidden = immediate;
            form.elements.date.required = !immediate;
            root.querySelector('[data-meeting-place]').hidden = mode.value !== 'PRESENTIEL';
            root.querySelector('[data-meeting-link]').hidden = mode.value !== 'EXTERNE';
            form.elements.lien_reunion_virtuelle.required = mode.value === 'EXTERNE';
            submit.textContent = immediate ? 'Créer et rejoindre' : 'Créer la réunion';
        }
        [type, mode, timing, ctm].forEach(field => field.addEventListener('change', refresh));
        triggers.forEach(button => button.addEventListener('click', () => {
            if (!capabilities) return;
            root.hidden = false;
            root.querySelector('[data-meeting-close-planner]').hidden = false;
            root.scrollIntoView({behavior: 'smooth', block: 'start'});
            form.elements.titre.focus({preventScroll: true});
        }));
        root.querySelector('[data-meeting-close-planner]').addEventListener('click', () => {
            root.hidden = true;
            triggers[0]?.focus();
        });
        fetch('/api/v1/reunions/capabilities/', {credentials: 'same-origin'})
            .then(async response => { if (!response.ok) throw new Error('Les droits de planification ne peuvent pas être chargés.'); return response.json(); })
            .then(data => {
                capabilities = data;
                if (!data.can_plan) {
                    document.querySelectorAll('[data-meeting-planner-note]').forEach(el => {
                        el.hidden = false; el.textContent = 'La création est réservée aux organisateurs habilités. Vos invitations restent accessibles ci-dessous.';
                    });
                    return;
                }
                options(type, data.types || [], 'Choisir le type');
                if (type.options.length === 2) type.selectedIndex = 1;
                if ([...type.options].some(option => option.value === 'CTC')) type.value = 'CTC';
                if (root.dataset.meetingGroup) type.value = 'WG';
                refresh();
                if (root.dataset.meetingGroup) {
                    const preset = data.workgroups.find(row => String(row.id) === root.dataset.meetingGroup);
                    if (preset) { ctm.value = String(preset.ctm_id); refresh(); group.value = String(preset.id); }
                }
                triggers.forEach(button => { button.hidden = false; });
                if (root.dataset.meetingEmbedded === 'true') root.hidden = false;
            }).catch(error => {
                document.querySelectorAll('[data-meeting-planner-note]').forEach(el => { el.hidden = false; el.textContent = error.message; });
            });
        form.addEventListener('submit', async event => {
            event.preventDefault();
            if (pending || !form.reportValidity()) return;
            const immediate = mode.value === 'SALLE' && timing.value === 'now';
            const payload = {type: type.value, titre: form.elements.titre.value.trim(), mode: mode.value,
                ordre_jour: form.elements.ordre_jour.value.trim(), commencer_maintenant: immediate,
                enregistrement_actif: false, consentement_enregistrement: false};
            if (!immediate) {
                const date = new Date(form.elements.date.value);
                if (!Number.isFinite(date.getTime())) { message('Indiquez une date et une heure valides.', true); return; }
                payload.date = date.toISOString();
            }
            if (['CTM', 'WG'].includes(type.value) && ctm.value) payload.ctm = Number(ctm.value);
            if (type.value === 'WG' && group.value) payload.wg = Number(group.value);
            if (mode.value === 'PRESENTIEL') payload.lieu = form.elements.lieu.value.trim();
            if (mode.value === 'EXTERNE') payload.lien_reunion_virtuelle = form.elements.lien_reunion_virtuelle.value.trim();
            pending = true; submit.disabled = true; message('Création de la réunion et préparation des invitations…', false);
            try {
                const response = await fetch('/api/v1/reunions/', {method: 'POST', credentials: 'same-origin',
                    headers: {'Content-Type': 'application/json', 'X-CSRFToken': form.elements.csrfmiddlewaretoken.value}, body: JSON.stringify(payload)});
                const data = await response.json().catch(() => ({}));
                if (!response.ok) {
                    const labels = {date: 'Date', titre: 'Titre', type: 'Type', ctm: 'Comité', wg: 'Groupe', mode: 'Mode', lien_reunion_virtuelle: 'Lien'};
                    const errors = Object.entries(data).map(([key, value]) => `${labels[key] ? labels[key] + ' : ' : ''}${Array.isArray(value) ? value.join(' ') : String(value)}`);
                    throw new Error(errors.join(' ') || 'La création a été refusée. Vérifiez les champs et votre habilitation.');
                }
                if (!Number.isInteger(data.id)) throw new Error('La réunion est créée, mais son ouverture a échoué. Retrouvez-la dans Mes réunions avant de recommencer.');
                message(immediate ? 'Réunion créée. Connexion à la salle…' : 'Réunion créée. Ouverture de la fiche…', false);
                const target = new URL(immediate ? `/app/salle/${data.id}/` : `/meeting/${data.id}/`, window.location.origin);
                target.searchParams.set('created', '1');
                if (root.closest('#view-reunions')) target.searchParams.set('retour', 'ctc');
                window.location.assign(target.href);
            } catch (error) {
                message(error.message || 'La réunion n’a pas pu être créée.', true); status.focus();
                pending = false; submit.disabled = false;
            }
        });
    }
    function init() { document.querySelectorAll('[data-meeting-planner]').forEach(initPlanner); }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, {once: true}); else init();
})();
