
from django import forms

from .models import PriceThresholdAlert


class PriceThresholdAlertForm(forms.ModelForm):

    class Meta:
        model = PriceThresholdAlert

        fields = [
            'commodity',
            'market',
            'unit',
            'condition',
            'threshold_price',
        ]

        widgets = {
            'commodity': forms.Select(
                attrs={'class': 'form-select'}
            ),

            'market': forms.Select(
                attrs={'class': 'form-select'}
            ),

            'unit': forms.Select(
                attrs={'class': 'form-select'}
            ),

            'condition': forms.Select(
                attrs={'class': 'form-select'}
            ),

            'threshold_price': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': '0.01',
                    'step': '0.01'
                }
            ),
        }

    def clean_threshold_price(self):

        price = self.cleaned_data['threshold_price']

        if price <= 0:
            raise forms.ValidationError(
                'Threshold price must be greater than zero.'
            )

        return price
