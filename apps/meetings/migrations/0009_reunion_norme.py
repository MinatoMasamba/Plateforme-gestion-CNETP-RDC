from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('meetings', '0008_processusverbaux_revision_reunion_document_links_and_more'),
        ('norms', '0015_normeversion_content_format'),
    ]

    operations = [
        migrations.AddField(
            model_name='reunion',
            name='norme',
            field=models.ForeignKey(
                blank=True,
                help_text="Norme soumise au vote de cette réunion (facultatif).",
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='reunions',
                to='norms.norme',
            ),
        ),
    ]
