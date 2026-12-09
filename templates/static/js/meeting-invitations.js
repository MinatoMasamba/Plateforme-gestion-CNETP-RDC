(function () {
    'use strict';
    function init(root) {
        if (root.dataset.ready) return;
        root.dataset.ready = 'true';
        const id = root.dataset.meetingInvitations;
        const status = root.querySelector('[data-meeting-invitation-status]');
        const invite = root.querySelector('[data-meeting-invite]');
        const search = root.querySelector('[data-meeting-search]');
        let searching = false, pending = false;
        async function load() {
            if (searching) return;
            searching = true;
            status.textContent = 'Recherche des personnes autorisées…';
            try {
                const response = await fetch(`/api/v1/reunions/${id}/invitation-candidates/?q=${encodeURIComponent(search.elements.q.value)}`, {credentials: 'same-origin'});
                const data = await response.json().catch(() => ({}));
                if (!response.ok) throw new Error(data.detail || 'La liste des personnes ne peut pas être chargée.');
                invite.elements.expert.replaceChildren(new Option('Choisir une personne', ''));
                (data.results || []).forEach(person => invite.elements.expert.add(new Option(`${person.name}${person.structure ? ' · ' + person.structure : ''}`, person.id)));
                status.textContent = data.results.length ? 'Les personnes déjà invitées ne figurent pas dans cette liste.' : 'Aucune autre personne trouvée dans ce cadre. Vérifiez la recherche ou les affectations confirmées.';
            } catch (error) { status.textContent = error.message; }
            finally { searching = false; }
        }
        search.addEventListener('submit', event => { event.preventDefault(); load(); });
        invite.addEventListener('submit', async event => {
            event.preventDefault();
            if (pending || !invite.reportValidity()) return;
            pending = true;
            const button = invite.querySelector('[type=submit]');button.disabled = true;
            status.textContent = 'Enregistrement de l’invitation…';
            try {
                const response = await fetch(`/api/v1/reunions/${id}/participants/`, {method: 'POST', credentials: 'same-origin',
                    headers: {'Content-Type': 'application/json', 'X-CSRFToken': root.querySelector('[name=csrfmiddlewaretoken]').value},
                    body: JSON.stringify({expert: Number(invite.elements.expert.value), role: 'MEMBRE', peut_parler: invite.elements.peut_parler.checked, peut_video: invite.elements.peut_video.checked})});
                const data = await response.json().catch(() => ({}));
                if (!response.ok) throw new Error(data.detail || Object.values(data).flat().join(' ') || 'Invitation refusée.');
                status.textContent = 'Invitation enregistrée. Actualisation des participants…';
                window.location.reload();
            } catch (error) { status.textContent = error.message || 'Impossible d’enregistrer l’invitation.';pending = false;button.disabled = false; }
        });
        load();
    }
    function start() { document.querySelectorAll('[data-meeting-invitations]').forEach(init); }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, {once: true}); else start();
})();
