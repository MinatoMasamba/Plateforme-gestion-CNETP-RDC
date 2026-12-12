import json
from django.core.management.base import BaseCommand
from apps.governance.models import CTM, WG


class Command(BaseCommand):
    help = 'Contrôle les désignations LEGACY sans créer de compte, de rôle ou de mandat.'

    def handle(self, **options):
        data = {
            'circuit': 'LEGACY',
            'ctm': list(CTM.objects.values('id', 'number', 'name', 'scientific_president_id', 'secretary_id', 'rapporteur_id', 'scope_mode')),
            'wg': list(WG.objects.values('id', 'ctm_id', 'name', 'president_id', 'secretary_id', 'rapporteur_id')),
            'rules': {
                'expert': 'Avis individuel, recommandation, RAS ; pas de rédaction normative.',
                'secretary': 'Rédaction du GT, consolidation et réponse motivée aux avis.',
                'president': 'Suivi et arbitrages du périmètre désigné ; convocations selon politique confirmée.',
                'vice_president': 'Suppléance sur délégation explicitement confirmée ; aucun compte déduit du titre.',
                'rapporteur': 'Projets de rapports et PV ; pas de rédaction normative au titre de rapporteur.',
                'st': 'Contrôle documentaire et transmissions, sans remplacer la validation scientifique.',
            },
            'activation': 'Les champs désignés sont pris en compte par les capacités ; aucune nomination Phoenix n’est recopiée.',
        }
        self.stdout.write(json.dumps(data, ensure_ascii=False, indent=2))
