from celery import shared_task
from .dispatch_delivery import deliver_dispatch_emails


@shared_task(name='messaging.deliver_institutional_dispatch', acks_late=True)
def deliver_institutional_dispatch(dispatch_id):
    return deliver_dispatch_emails(dispatch_id)


@shared_task(name='messaging.deliver_communication_emails', acks_late=True)
def deliver_communication_emails(campaign_id):
    from .communication_services import deliver_communication_emails as deliver

    return deliver(campaign_id)
