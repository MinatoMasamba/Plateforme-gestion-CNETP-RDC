"""Formulaires du centre de communication CNE-ITP."""
from django import forms

from apps.governance.models import GroupeCible, Organe
from apps.governance.phoenix_runtime import current_organisation_version

from .communication_models import CommunicationCampaign, CommunicationTemplate
from .communication_services import ROLE_LABELS


class CampaignForm(forms.ModelForm):
    class Meta:
        model = CommunicationCampaign
        fields = ('kind', 'title', 'subject', 'sender_name', 'template', 'body_html', 'body_text', 'requires_approval')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'console-input', 'maxlength': 250}),
            'subject': forms.TextInput(attrs={'class': 'console-input', 'maxlength': 250}),
            'sender_name': forms.TextInput(attrs={'class': 'console-input', 'maxlength': 160}),
            'kind': forms.Select(attrs={'class': 'console-input'}),
            'template': forms.Select(attrs={'class': 'console-input'}),
            'body_html': forms.Textarea(attrs={'class': 'console-input console-code', 'rows': 18}),
            'body_text': forms.Textarea(attrs={'class': 'console-input', 'rows': 8}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['template'].queryset = CommunicationTemplate.objects.filter(is_active=True)
        self.fields['template'].empty_label = 'Aucun modèle — contenu libre'
        self.fields['body_html'].help_text = 'HTML institutionnel. Les variables {{ nom }}, {{ prenom }}, {{ email }} et {{ organisation }} sont personnalisées à l’envoi.'
        self.fields['body_text'].help_text = 'Version texte de secours pour les clients de messagerie sans HTML.'
        self.fields['requires_approval'].help_text = 'Si activé, un autre responsable doit approuver avant l’envoi collectif.'

    def clean(self):
        cleaned = super().clean()
        html = (cleaned.get('body_html') or '').strip()
        text = (cleaned.get('body_text') or '').strip()
        if not html and not text and not self.instance.pk:
            raise forms.ValidationError('Renseignez un contenu HTML ou une version texte.')
        return cleaned


class AudienceForm(forms.Form):
    all_eligible_experts = forms.BooleanField(required=False, label='Tous les experts actifs')
    include_st_coordination = forms.BooleanField(required=False, label='Coordination du Secrétariat technique')
    sc_ids = forms.ModelMultipleChoiceField(required=False, queryset=Organe.objects.none(), label='Sous-commissions')
    gt_ids = forms.ModelMultipleChoiceField(required=False, queryset=GroupeCible.objects.none(), label='Groupes de travail')
    role_codes = forms.MultipleChoiceField(required=False, choices=[(key, label) for key, label in ROLE_LABELS.items()], label='Rôles institutionnels')
    manual_entries = forms.CharField(required=False, widget=forms.Textarea(attrs={'class': 'console-input', 'rows': 5}), label='Sélection manuelle',
        help_text='Un identifiant utilisateur ou une adresse e-mail par ligne.')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        version = current_organisation_version()
        if version:
            self.fields['sc_ids'].queryset = Organe.objects.filter(version=version, type='SC', status__in=('VALIDATED', 'ACTIVE')).order_by('code')
            self.fields['gt_ids'].queryset = GroupeCible.objects.filter(sc__version=version, sc__status__in=('VALIDATED', 'ACTIVE')).select_related('sc').order_by('sc__code', 'code')
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.setdefault('class', 'console-check')
            elif isinstance(field.widget, (forms.SelectMultiple, forms.Select)):
                field.widget.attrs.setdefault('class', 'console-input')
            elif not isinstance(field.widget, forms.Textarea):
                field.widget.attrs.setdefault('class', 'console-input')

    def audience_payload(self):
        entries = [line.strip() for line in (self.cleaned_data.get('manual_entries') or '').splitlines() if line.strip()]
        return {
            'all_eligible_experts': bool(self.cleaned_data.get('all_eligible_experts')),
            'include_st_coordination': bool(self.cleaned_data.get('include_st_coordination')),
            'sc_ids': [item.pk for item in self.cleaned_data.get('sc_ids') or []],
            'gt_ids': [item.pk for item in self.cleaned_data.get('gt_ids') or []],
            'role_codes': list(self.cleaned_data.get('role_codes') or []),
            'manual_entries': entries,
        }


class AttachmentUploadForm(forms.Form):
    files = forms.FileField(required=False, widget=forms.ClearableFileInput(attrs={'class': 'console-input'}))


class TestSendForm(forms.Form):
    email = forms.EmailField(label='Adresse interne de test', widget=forms.EmailInput(attrs={'class': 'console-input'}))


class ApprovalForm(forms.Form):
    comment = forms.CharField(required=False, label='Commentaire', widget=forms.Textarea(attrs={'class': 'console-input', 'rows': 3}))


class SendForm(forms.Form):
    confirm = forms.BooleanField(required=True, label='Je confirme l’envoi collectif après vérification du contenu et des destinataires.')


class ArchiveSearchForm(forms.Form):
    q = forms.CharField(required=False, label='Recherche', widget=forms.TextInput(attrs={'class': 'console-input', 'placeholder': 'Numéro, objet, titre, émetteur, destinataire…'}))
    kind = forms.ChoiceField(required=False, choices=[('', 'Tous les types')] + list(CommunicationCampaign.Kind.choices), widget=forms.Select(attrs={'class': 'console-input'}))
    date_from = forms.DateField(required=False, label='Du', widget=forms.DateInput(attrs={'class': 'console-input', 'type': 'date'}))
    date_to = forms.DateField(required=False, label='Au', widget=forms.DateInput(attrs={'class': 'console-input', 'type': 'date'}))
