"""Conservation factuelle des votes de réunion vers la norme explicitement liée.

La clôture d'une réunion ne constitue jamais à elle seule une décision
institutionnelle de transition de cycle de vie.
"""

from django.db import transaction

from apps.norms.models import NormeVote

VOTE_MAP = {
    'POUR': 'FOR',
    'CONTRE': 'AGAINST',
    'ABSTENTION': 'ABSTAIN',
}

def resolve_norme_for_reunion(reunion):
    """N'utiliser qu'un rattachement explicite et cohérent."""
    norme = reunion.norme if reunion.norme_id else None
    if norme is None:
        return None
    meeting_ctm_id = reunion.ctm_id or (
        reunion.wg.ctm_id if reunion.wg_id else None
    )
    if norme.ctm_id != meeting_ctm_id:
        return None
    if reunion.wg_id and norme.wg_id != reunion.wg_id:
        return None
    return norme


def apply_reunion_votes_to_norme(reunion):
    """Recopie les votes de la réunion vers la norme et applique la majorité.

    Retourne la norme traitée, ou ``None`` si aucun rattachement n'a pu être
    établi ou si la réunion n'a exprimé aucun vote.
    """
    if not reunion.votes.exists():
        return None

    norme = resolve_norme_for_reunion(reunion)
    if norme is None:
        return None

    with transaction.atomic():
        for reunion_vote in reunion.votes.select_related('expert'):
            NormeVote.objects.update_or_create(
                norme=norme,
                voter=reunion_vote.expert,
                defaults={
                    'vote': VOTE_MAP.get(reunion_vote.choix, 'ABSTAIN'),
                    'justification': reunion_vote.justification or '',
                },
            )

    return norme
