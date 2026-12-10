from django.db import migrations, models
import apps.messaging.dispatch_models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('norms', '0001_initial'),
        ('messaging', '0011_seed_communication_templates'),
    ]

    operations = [
        migrations.AddField(
            model_name='message',
            name='is_technical_note',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='message',
            name='source_document',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='annotated_messages', to='norms.norme'),
        ),
        migrations.AddField(
            model_name='message',
            name='selection_start',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='message',
            name='selection_end',
            field=models.PositiveIntegerField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='message',
            name='attachment',
            field=models.FileField(blank=True, default='', storage=apps.messaging.dispatch_models.DispatchPrivateStorage(), upload_to=apps.messaging.dispatch_models.dispatch_upload_to),
        ),
        migrations.AddField(
            model_name='message',
            name='attachment_name',
            field=models.CharField(blank=True, default='', max_length=255),
        ),
        migrations.AddField(
            model_name='message',
            name='attachment_size',
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name='message',
            name='attachment_mime',
            field=models.CharField(blank=True, default='', max_length=120),
        ),
    ]
