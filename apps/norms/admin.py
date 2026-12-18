from django.contrib import admin
from django.apps import apps
from django.db import models as django_models

from .models import (
    NormativeCodingRule, Norme, NormeVersion, ChangementVersion,
    NormeContentBlock, NormeDocumentImport, NormeCoding, NormeCodingEvent,
    NormeTechnicalNote, NormeTechnicalNoteRevision, NormeAssistanceDraft,
    NormeReadVisit,
)


class NormsModelAdmin(admin.ModelAdmin):
    save_as = True
    save_on_top = True
    list_per_page = 50
    ordering = ("-pk",)
    show_full_result_count = True

    def get_list_display(self, request):
        fields = [
            field.name
            for field in self.model._meta.fields
            if field.editable and not isinstance(field, django_models.ManyToManyField)
        ]
        return fields or ("__str__",)

    def get_search_fields(self, request):
        return [
            field.name
            for field in self.model._meta.fields
            if isinstance(field, (django_models.CharField, django_models.TextField))
        ]

    def get_list_filter(self, request):
        return [
            field.name
            for field in self.model._meta.fields
            if field.choices
            or isinstance(
                field,
                (
                    django_models.BooleanField,
                    django_models.DateField,
                    django_models.DateTimeField,
                    django_models.ForeignKey,
                ),
            )
        ]

    def get_readonly_fields(self, request, obj=None):
        return [
            field.name
            for field in self.model._meta.fields
            if getattr(field, "auto_now", False) or getattr(field, "auto_now_add", False)
        ]

    def get_fieldsets(self, request, obj=None):
        fields = [
            field.name for field in self.model._meta.fields
            if field.editable and not isinstance(field, django_models.AutoField)
        ]
        return [(None, {"fields": fields})]

    def has_add_permission(self, request):
        return True

    def has_change_permission(self, request, obj=None):
        return True

    def has_delete_permission(self, request, obj=None):
        return True

    def has_view_permission(self, request, obj=None):
        return True


class NormeVersionInline(admin.TabularInline):
    model = NormeVersion
    extra = 0
    fields = ("version_number", "title", "version_author", "is_draft", "created_at")
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class ChangementVersionInline(admin.TabularInline):
    model = ChangementVersion
    fk_name = "version"
    extra = 0
    fields = (
        "section",
        "change_type",
        "previous_version",
        "old_text",
        "new_text",
        "change_reason",
    )


class NormeAdmin(NormsModelAdmin):
    list_display = (
        "reference_number",
        "title",
        "standard_family",
        "norm_type",
        "target_count",
        "status",
        "ctm",
        "wg",
        "is_public",
        "publication_date",
        "locked_by",
    )
    search_fields = (
        "reference_number",
        "title",
        "standard_family",
        "iso_reference",
        "arso_reference",
        "jo_reference",
        "tags",
    )
    list_filter = ("standard_family", "norm_type", "status", "ctm", "wg", "is_public", "publication_date")
    inlines = (NormeVersionInline,)


class NormeVersionAdmin(NormsModelAdmin):
    list_display = ("norme", "version_number", "is_draft", "version_author", "created_at")
    search_fields = ("norme__reference_number", "title", "summary")
    list_filter = ("is_draft", "version_author", "created_at")
    inlines = (ChangementVersionInline,)

    def get_readonly_fields(self, request, obj=None):
        return [field.name for field in self.model._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class ChangementVersionAdmin(NormsModelAdmin):
    list_display = ("version", "section", "change_type", "previous_version")
    search_fields = (
        "version__norme__reference_number",
        "section",
        "old_text",
        "new_text",
        "change_reason",
    )
    list_filter = ("change_type",)


class NormeContentBlockAdmin(NormeVersionAdmin):
    inlines = ()
    list_display = ("version", "kind", "code", "title", "position")
    search_fields = ("version__norme__reference_number", "title", "code", "body")
    list_filter = ("kind", "version")


class NormeDocumentImportAdmin(NormsModelAdmin):
    list_display = ("filename", "document_type", "paragraph_count", "imported_at")
    search_fields = ("filename", "source_path")
    list_filter = ("document_type",)


class NormeCodingAdmin(NormsModelAdmin):
    list_display = ("norme", "state", "provisional_code", "official_code", "original_norme")
    readonly_fields = (
        "norme", "rule", "original_norme", "state", "sequence",
        "provisional_code", "official_code", "code_key", "block_reason",
        "authority_reference", "confirmed_by", "confirmed_at", "created_at",
        "updated_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class NormeCodingEventAdmin(NormeCodingAdmin):
    list_display = ("coding", "action", "state", "code", "actor", "created_at")
    readonly_fields = [field.name for field in NormeCodingEvent._meta.fields]


admin.site.register(Norme, NormeAdmin)
admin.site.register(NormeVersion, NormeVersionAdmin)
admin.site.register(ChangementVersion, ChangementVersionAdmin)
admin.site.register(NormeContentBlock, NormeContentBlockAdmin)
admin.site.register(NormeDocumentImport, NormeDocumentImportAdmin)
admin.site.register(NormativeCodingRule, NormsModelAdmin)
admin.site.register(NormeCoding, NormeCodingAdmin)
admin.site.register(NormeCodingEvent, NormeCodingEventAdmin)


class EditorialEvidenceAdmin(admin.ModelAdmin):
    def get_fields(self, request, obj=None):
        return [field.name for field in self.model._meta.fields if field.name != 'attachment']

    def get_readonly_fields(self, request, obj=None):
        return [field.name for field in self.model._meta.fields]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(NormeTechnicalNote, EditorialEvidenceAdmin)
admin.site.register(NormeTechnicalNoteRevision, EditorialEvidenceAdmin)
admin.site.register(NormeAssistanceDraft, EditorialEvidenceAdmin)


@admin.register(NormeReadVisit)
class NormeReadVisitAdmin(EditorialEvidenceAdmin):
    list_display = ('personne', 'norme', 'duree_active', 'read_at')
    list_filter = ('read_at',)
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'norme__reference_number', 'norme__title')
    ordering = ('-read_at',)
    list_select_related = ('user', 'norme')

    @admin.display(description='Personne', ordering='user__username')
    def personne(self, obj):
        return obj.user.get_full_name() or obj.user.username

    @admin.display(description='Durée active')
    def duree_active(self, obj):
        return f'{obj.active_seconds} s'

    def get_queryset(self, request):
        return super().get_queryset(request).filter(read_at__isnull=False)

from django.apps import apps as django_apps

app_config = django_apps.get_app_config("norms")
for model in app_config.get_models():
    try:
        if model in {
            Norme, NormeVersion, ChangementVersion, NormeContentBlock,
            NormeDocumentImport, NormativeCodingRule, NormeCoding, NormeCodingEvent,
        }:
            continue
        admin.site.register(model, NormsModelAdmin)
    except admin.sites.AlreadyRegistered:
        pass
