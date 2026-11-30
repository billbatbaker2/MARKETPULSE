from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from django.utils import timezone
from .models import Commodity, Market, Unit, PriceObservation

class RegistrationForm(UserCreationForm):

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email'
        })
    )

    class Meta:
        model = User
        fields = [
            'username',
            'email',
            'password1',
            'password2',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']

        if commit:
            user.save()

        return user


class PriceObservationForm(forms.ModelForm):

    class Meta:
        model = PriceObservation

        fields = [
            'commodity',
            'market',
            'unit',
            'price',
            'quantity',
            'availability',
            'observed_at',
            'notes',
        ]

        widgets = {
            'commodity': forms.Select(attrs={
                'class': 'form-select'
            }),

            'market': forms.Select(attrs={
                'class': 'form-select'
            }),

            'unit': forms.Select(attrs={
                'class': 'form-select'
            }),

            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter price in XAF',
                'min': '0.01',
                'step': '0.01'
            }),

            'quantity': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0.001',
                'step': '0.001'
            }),

            'availability': forms.Select(attrs={
                'class': 'form-select'
            }),

            'observed_at': forms.DateTimeInput(
                attrs={
                    'class': 'form-control',
                    'type': 'datetime-local'
                },
                format='%Y-%m-%dT%H:%M'
            ),

            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Optional observations about this commodity'
            }),
        }

        labels = {
            'commodity': 'Food Commodity',
            'market': 'Market Location',
            'unit': 'Measurement Unit',
            'price': 'Price (XAF)',
            'quantity': 'Quantity',
            'availability': 'Market Availability',
            'observed_at': 'Date and Time Observed',
            'notes': 'Additional Notes',
        }
def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)

    self.fields['commodity'].queryset = Commodity.objects.filter(
        is_active=True
    )

    self.fields['market'].queryset = Market.objects.filter(
        is_active=True
    )

    self.fields['unit'].queryset = Unit.objects.all()
    
    def clean_price(self):
        price = self.cleaned_data.get('price')

        if price is not None and price <= 0:
            raise forms.ValidationError(
                'Price must be greater than zero.'
            )

        return price

    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')

        if quantity is not None and quantity <= 0:
            raise forms.ValidationError(
                'Quantity must be greater than zero.'
            )

        return quantity