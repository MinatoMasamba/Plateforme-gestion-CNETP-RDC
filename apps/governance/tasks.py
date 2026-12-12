from celery import shared_task


@shared_task
def close_expired_temporary_sc():
    from django.core.management import call_command
    call_command('close_temporary_sc')
