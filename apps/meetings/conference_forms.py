from datetime import timedelta
from pathlib import Path

from django import forms
from django.utils import timezone

from apps.core.models import User


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class ConferenceFilesField(forms.FileField):
    def clean(self, data, initial=None):
        uploads = data if isinstance(data, (list, tuple)) else ([data] if data else [])
        if len(uploads) > 10:
            raise forms.ValidationError('Ajoutez au maximum 10 fichiers.')
        result = []
        for upload in uploads:
            item = super().clean(upload, initial)
            if item.size > 10 * 1024 * 1024:
                raise forms.ValidationError('Chaque fichier doit peser au maximum 10 Mo.')
            if Path(item.name).suffix.lower() not in ('.pdf', '.docx', '.xlsx', '.pptx', '.txt'):
                raise forms.ValidationError('Formats acceptés : PDF, DOCX, XLSX, PPTX et TXT.')
            result.append(item)
        return result


class ConferenceForm(forms.Form):
    titre = forms.CharField(label='Titre de la conférence', max_length=255)
    date = forms.DateTimeField(label='Date et heure', widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}))
    description = forms.CharField(label='Description', required=False, widget=forms.Textarea(attrs={'rows': 3}))
    ordre_jour = forms.CharField(label='Ordre du jour', widget=forms.Textarea(attrs={'rows': 5}))
    salle_attente = forms.BooleanField(label='Admission par le modérateur', initial=True, required=False)
    captation = forms.BooleanField(label='Prévoir une captation et l’annoncer avant l’entrée', required=False)
    experts = forms.ModelMultipleChoiceField(label='Experts invités', queryset=User.objects.none(), required=False,
                                             help_text='Sélection explicite ; aucun droit n’est déduit d’une appartenance à une SC.')
    observateurs = forms.ModelMultipleChoiceField(label='Observateurs autorisés (comptes existants)', queryset=User.objects.none(), required=False)
    moderateurs = forms.ModelMultipleChoiceField(label='Modérateurs supplémentaires', queryset=User.objects.none(), required=False,
                                                 help_text='Le créateur est modérateur. Les comptes choisis ici pourront admettre les invités et piloter les sources.')
    fichiers = ConferenceFilesField(label='Importer des documents', required=False, widget=MultipleFileInput(attrs={'accept': '.pdf,.docx,.xlsx,.pptx,.txt'}))
    documents = forms.CharField(label='Documents (une URL http(s) par ligne)', required=False, widget=forms.Textarea(attrs={'rows': 3}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        accounts = User.objects.filter(is_active=True).order_by('last_name', 'first_name', 'email')
        self.fields['experts'].queryset = accounts.filter(expert_profile__status='ACTIVE')
        self.fields['observateurs'].queryset = accounts
        self.fields['moderateurs'].queryset = accounts
        for name in ('salle_attente', 'captation'):
            self.fields[name].widget.attrs['role'] = 'switch'

    def clean_date(self):
        value = self.cleaned_data['date']
        if value < timezone.now() - timedelta(minutes=15):
            raise forms.ValidationError('Choisissez une date actuelle ou à venir.')
        return value

    def clean_documents(self):
        validator = forms.URLField()
        result = []
        for value in self.cleaned_data.get('documents', '').splitlines():
            if value.strip():
                url = validator.clean(value.strip())
                if not url.startswith(('https://', 'http://')):
                    raise forms.ValidationError('Seuls les liens http(s) sont acceptés.')
                result.append({'title': url, 'url': url})
        return result

    def clean(self):
        data = super().clean()
        groups = [set(u.pk for u in data.get(field, [])) for field in ('experts', 'observateurs', 'moderateurs')]
        if any(groups[a] & groups[b] for a, b in ((0, 1), (0, 2), (1, 2))):
            raise forms.ValidationError('Choisissez un seul rôle par compte.')
        return data
