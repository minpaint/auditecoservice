import re
from django import forms
from .models import LeadRequest, Service


class LeadRequestForm(forms.ModelForm):
    """Accessible, progressive-enhancement lead/quote/callback form."""

    # Honeypot field hidden from users and assistive technologies
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                'tabindex': '-1',
                'aria-hidden': 'true',
                'autocomplete': 'off',
            }
        ),
    )

    class Meta:
        model = LeadRequest
        fields = [
            'request_type',
            'name',
            'phone',
            'email',
            'company',
            'service',
            'workplaces_count',
            'message',
            'consent_given',
        ]
        widgets = {
            'request_type': forms.HiddenInput(),
            'name': forms.TextInput(
                attrs={
                    'autocomplete': 'name',
                    'placeholder': 'Елена Иванова',
                    'required': True,
                    'minlength': '2',
                    'maxlength': '120',
                }
            ),
            'phone': forms.TextInput(
                attrs={
                    'type': 'tel',
                    'inputmode': 'tel',
                    'autocomplete': 'tel',
                    'placeholder': '+375 (29) 123-45-67',
                    'required': True,
                    'pattern': r'[\d\s\+\-\(\)]{7,25}',
                }
            ),
            'email': forms.EmailInput(
                attrs={
                    'autocomplete': 'email',
                    'autocorrect': 'off',
                    'autocapitalize': 'none',
                    'spellcheck': 'false',
                    'placeholder': 'info@company.by',
                }
            ),
            'company': forms.TextInput(
                attrs={
                    'autocomplete': 'organization',
                    'placeholder': 'ООО «Пример»',
                    'maxlength': '180',
                }
            ),
            'service': forms.Select(),
            'workplaces_count': forms.NumberInput(
                attrs={
                    'min': '1',
                    'max': '50000',
                    'inputmode': 'numeric',
                    'placeholder': 'Например, 25',
                }
            ),
            'message': forms.Textarea(
                attrs={
                    'rows': 3,
                    'placeholder': 'Опишите задачу, объект или желаемые сроки…',
                }
            ),
            'consent_given': forms.CheckboxInput(
                attrs={
                    'required': True,
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['service'].queryset = Service.objects.filter(
            is_active=True, parent__isnull=True
        ).order_by('order', 'id')
        self.fields['service'].empty_label = 'Выберите услугу'
        self.fields['consent_given'].initial = True
        self.fields['consent_given'].required = True

    def clean_phone(self) -> str:
        phone = (self.cleaned_data.get('phone') or '').strip()
        digits = re.sub(r'\D', '', phone)
        if len(digits) < 7 or len(digits) > 15:
            raise forms.ValidationError(
                'Укажите корректный номер телефона (от 7 до 15 цифр, например +375 (29) 163-43-66).'
            )
        return phone

    def clean_consent_given(self) -> bool:
        consent = self.cleaned_data.get('consent_given')
        if not consent:
            raise forms.ValidationError(
                'Необходимо согласие на обработку персональных данных.'
            )
        return consent
