"""Synchronisation des votes de réunion vers le cycle de vie des normes.

Une réunion CTM/GT peut porter sur une norme précise (``Reunion.norme``).
Lors de la clôture, les votes exprimés sont recopiés en ``NormeVote`` puis la
règle de majorité existante (plus de 50 % de votes favorables) est appliquée
pour faire passer la norme en revue CTM.

À défaut de lien explicite, la norme est résolue automatiquement lorsque le
périmètre de la réunion (GT, sinon CTM) ne contient qu'une seule norme encore
votable. En cas d'ambiguïté, rien n'est modifié.
"""

from django.db import transaction

from apps.norms.models import Norme, NormeVote

VOTE_MAP = {
    'POUR': 'FOR',
    'CONTRE': 'AGAINST',
    'ABSTENTION': 'ABSTAIN',
}

VOTABLE_STATUSES = ('DRAFT', 'INTERNAL_REVIEW')
AUTO_TYPES = ('CTM', 'WG')


def _promote_norme(norme):
    # Import différé pour éviter que les modèles applicatifs dépendent de l'API.
    from api.v1.validation.views import promote_norme_to_ctc_if_vote_passes

    return promote_norme_to_ctc_if_vote_passes(norme)


def resolve_norme_for_reunion(reunion):
    """Retourne la norme ciblée par la réunion, ou ``None`` si indéterminée."""
    if reunion.norme_id:
        return reunion.norme

    if reunion.type not in AUTO_TYPES:
        return None

    qs = Norme.objects.filter(status__in=VOTABLE_STATUSES)
    if reunion.wg_id:
        qs = qs.filter(wg_id=reunion.wg_id)
    elif reunion.ctm_id:
        qs = qs.filter(ctm_id=reunion.ctm_id)
    else:
        return None

    candidates = list(qs.order_by('id')[:2])
    if len(candidates) == 1:
        return candidates[0]
    return None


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

        if reunion.norme_id != norme.id:
            reunion.norme = norme
            reunion.save(update_fields=['norme', 'updated_at'])

        _promote_norme(norme)

    return norme
