
from django import forms
from .models import Ride, Payment


class RideRequestForm(forms.ModelForm):

    class Meta:
        model = Ride
        fields = ['pickup_location', 'destination']

        widgets = {
            'pickup_location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your pickup location'
            }),

            'destination': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your destination'
            }),
        }


class FareProposalForm(forms.ModelForm):

    class Meta:
        model = Ride
        fields = ['proposed_fare']

        widgets = {
            'proposed_fare': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter fare in RWF',
                'min': '1',
                'step': '1'
            })
        }

    def clean_proposed_fare(self):
        fare = self.cleaned_data.get('proposed_fare')

        if fare is None or fare <= 0:
            raise forms.ValidationError(
                'Please enter a fare greater than zero.'
            )

        return fare


# NEW PAYMENT FORM
class PaymentForm(forms.ModelForm):

    class Meta:
        model = Payment

        fields = ['payment_method']

        widgets = {
            'payment_method': forms.Select(attrs={
                'class': 'form-control'
            }),
        }
