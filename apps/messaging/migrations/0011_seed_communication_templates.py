from django.db import migrations

TEMPLATES = [
    {
        'code': 'COUR-01',
        'name': 'Lettre et note officielle',
        'description': 'Courrier ou note officielle CNE-ITP, sans page de couverture.',
        'subject_template': 'Note officielle — {{ objet }}',
        'text_body': (
            "Objet : {{ objet }}\n\n"
            "Madame, Monsieur,\n\n"
            "Nous portons à votre attention la communication institutionnelle suivante.\n\n"
            "{{ contenu }}\n\n"
            "Veuillez agréer, Madame, Monsieur, l’expression de nos salutations distinguées.\n\n"
            "Pour le CNE-ITP"
        ),
        'html_body': (
            '<p style="margin:0 0 14px;">Madame, Monsieur,</p>'
            '<p style="margin:0 0 14px;">Nous portons à votre attention la communication institutionnelle suivante.</p>'
            '<p style="margin:0 0 14px;"><strong>{{ objet }}</strong></p>'
            '<p style="margin:0 0 14px;">{{ contenu }}</p>'
            '<p style="margin:0 0 14px;">Veuillez agréer, Madame, Monsieur, l’expression de nos salutations distinguées.</p>'
            '<p style="margin:0;">Pour le CNE-ITP</p>'
        ),
        'sort_order': 10,
    },
    {
        'code': 'GUIDE-01',
        'name': 'Guide de formation ou de procédure',
        'description': 'Guide institutionnel de formation ou de procédure, avec structure pédagogique.',
        'subject_template': 'Guide — {{ objet }}',
        'text_body': (
            "Objet : {{ objet }}\n\n"
            "Le CNE-ITP met à votre disposition le guide suivant.\n\n"
            "1. Objet du guide\n{{ objet }}\n\n"
            "2. Public concerné\n{{ organisation }}\n\n"
            "3. Contenu et modalités\n{{ contenu }}\n\n"
            "4. Suivi et évaluation\nLes bénéficiaires sont invités à appliquer les dispositions du guide et à signaler toute difficulté à la coordination."
        ),
        'html_body': (
            '<p style="margin:0 0 14px;">Le CNE-ITP met à votre disposition le guide suivant.</p>'
            '<h2 style="margin:18px 0 8px;font-size:17px;color:#101f35;">1. Objet du guide</h2>'
            '<p style="margin:0 0 14px;">{{ objet }}</p>'
            '<h2 style="margin:18px 0 8px;font-size:17px;color:#101f35;">2. Public concerné</h2>'
            '<p style="margin:0 0 14px;">{{ organisation }}</p>'
            '<h2 style="margin:18px 0 8px;font-size:17px;color:#101f35;">3. Contenu et modalités</h2>'
            '<p style="margin:0 0 14px;">{{ contenu }}</p>'
            '<h2 style="margin:18px 0 8px;font-size:17px;color:#101f35;">4. Suivi et évaluation</h2>'
            '<p style="margin:0;">Les bénéficiaires sont invités à appliquer les dispositions du guide et à signaler toute difficulté à la coordination.</p>'
        ),
        'sort_order': 20,
    },
    {
        'code': 'RAP-01',
        'name': 'Rapport d’activité et de performance',
        'description': 'Rapport institutionnel de suivi des activités, résultats et indicateurs.',
        'subject_template': 'Rapport d’activité — {{ objet }}',
        'text_body': (
            "Objet : {{ objet }}\n\n"
            "Synthèse\n{{ contenu }}\n\n"
            "Résultats et indicateurs\nLes résultats consolidés sont présentés dans les pièces jointes.\n\n"
            "Recommandations\nLa coordination remercie les destinataires de transmettre leurs observations."
        ),
        'html_body': (
            '<h2 style="margin:0 0 8px;font-size:17px;color:#101f35;">Synthèse</h2>'
            '<p style="margin:0 0 14px;">{{ contenu }}</p>'
            '<h2 style="margin:18px 0 8px;font-size:17px;color:#101f35;">Résultats et indicateurs</h2>'
            '<p style="margin:0 0 14px;">Les résultats consolidés sont présentés dans les pièces jointes.</p>'
            '<h2 style="margin:18px 0 8px;font-size:17px;color:#101f35;">Recommandations</h2>'
            '<p style="margin:0;">La coordination remercie les destinataires de transmettre leurs observations.</p>'
        ),
        'sort_order': 30,
    },
]


def seed(apps, schema_editor):
    Template = apps.get_model('messaging', 'CommunicationTemplate')
    for item in TEMPLATES:
        Template.objects.update_or_create(code=item['code'], defaults=item)


def unseed(apps, schema_editor):
    Template = apps.get_model('messaging', 'CommunicationTemplate')
    Template.objects.filter(code__in=[item['code'] for item in TEMPLATES]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('messaging', '0010_communicationcampaign_communicationevent_and_more'),
    ]

    operations = [
        migrations.RunPython(seed, unseed),
    ]
