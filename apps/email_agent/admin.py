from django.contrib import admin, messages

from .models import EmailAgentRun, EmailReply, EmailThread, InboundEmail
from .services.reply import approve_and_send, reject


@admin.register(EmailThread)
class EmailThreadAdmin(admin.ModelAdmin):
    list_display = ['id', 'subject', 'expert', 'last_activity', 'created_at']
    list_filter = ['last_activity']
    search_fields = ['subject', 'thread_key', 'expert__user__email']
    readonly_fields = ['thread_key', 'created_at', 'updated_at', 'last_activity']


class EmailReplyInline(admin.TabularInline):
    model = EmailReply
    extra = 0
    readonly_fields = [
        'status', 'category', 'confidence', 'escalated', 'sent_at',
        'sent_message_id', 'send_error', 'created_at',
    ]
    can_delete = False


@admin.register(InboundEmail)
class InboundEmailAdmin(admin.ModelAdmin):
    list_display = ['id', 'sender_email', 'subject', 'status', 'expert', 'received_at']
    list_filter = ['status', 'received_at']
    search_fields = ['sender_email', 'sender_name', 'subject', 'message_id']
    readonly_fields = [
        'message_id', 'sender_email', 'sender_name', 'subject', 'body_text',
        'body_html', 'headers', 'received_at', 'raw_size', 'created_at', 'updated_at',
    ]
    inlines = [EmailReplyInline]


@admin.register(EmailReply)
class EmailReplyAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'inbound', 'status', 'category', 'confidence', 'escalated', 'created_at',
    ]
    list_filter = ['status', 'category', 'escalated']
    search_fields = ['inbound__sender_email', 'inbound__subject', 'body']
    readonly_fields = [
        'inbound', 'thread', 'expert', 'category', 'confidence', 'sources',
        'escalated', 'sent_at', 'sent_message_id', 'send_error', 'created_at', 'updated_at',
    ]
    actions = ['approve_and_send_selected', 'reject_selected']

    @admin.action(description="Approuver et envoyer les brouillons sélectionnés")
    def approve_and_send_selected(self, request, queryset):
        sent = 0
        for reply in queryset.filter(status__in=['DRAFT', 'APPROVED']):
            if approve_and_send(reply, reviewer=request.user):
                sent += 1
        self.message_user(request, f"{sent} réponse(s) envoyée(s).", messages.SUCCESS)

    @admin.action(description="Rejeter les brouillons sélectionnés")
    def reject_selected(self, request, queryset):
        rejected = 0
        for reply in queryset.filter(status__in=['DRAFT', 'APPROVED']):
            if reject(reply, reviewer=request.user):
                rejected += 1
        self.message_user(request, f"{rejected} réponse(s) rejetée(s).", messages.WARNING)


@admin.register(EmailAgentRun)
class EmailAgentRunAdmin(admin.ModelAdmin):
    list_display = ['id', 'inbound', 'mode', 'category', 'confidence', 'escalated', 'outcome', 'created_at']
    list_filter = ['outcome', 'mode', 'category', 'escalated']
    search_fields = ['inbound__sender_email', 'inbound__subject', 'error']
    readonly_fields = [
        'inbound', 'expert', 'mode', 'category', 'confidence', 'sources',
        'escalated', 'outcome', 'error', 'created_at', 'updated_at',
    ]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
