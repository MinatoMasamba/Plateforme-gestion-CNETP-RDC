from django import template
from apps.meetings.services.joining import availability_for_user

register = template.Library()


@register.filter
def meeting_join_availability(reunion, user):
    return availability_for_user(reunion, user)
