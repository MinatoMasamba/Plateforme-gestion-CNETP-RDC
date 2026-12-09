import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('experts', '0008_profileupdate_profileupdateevent'),
        ('governance', '0052_report_template_composition'),
    ]

    operations = [
        migrations.AddField(
            model_name='ctcprocessus',
            name='consolidation_comment',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='ctcprocessus',
            name='correction_comment',
            field=models.TextField(blank=True),
        ),
        migrations.AddField(
            model_name='ctcprocessus',
            name='correction_reference',
            field=models.CharField(blank=True, max_length=500),
        ),
        migrations.AddField(
            model_name='ctcprocessus',
            name='resumed_from_sc_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='ctcprocessus',
            name='resumed_from_sc_by',
            field=models.ForeignKey(
                blank=True,
                help_text='Coordonnateur ayant réintroduit le dossier corrigé par la sous-commission',
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='resumed_norms',
                to='experts.expert',
            ),
        ),
        migrations.AddField(
            model_name='ctcprocessus',
            name='sig_evidence',
            field=models.TextField(
                blank=True,
                help_text='Référence ou description de la preuve du traitement SIG',
            ),
        ),
    ]
