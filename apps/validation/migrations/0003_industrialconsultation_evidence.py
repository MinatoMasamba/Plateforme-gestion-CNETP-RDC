from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('validation', '0002_ecologicalreview_economicreview_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='industrialconsultation',
            name='evidence',
            field=models.TextField(
                blank=True,
                help_text='Référence vérifiable de la preuve de consultation',
            ),
        ),
    ]
