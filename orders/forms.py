
from django import forms
from .models import Order


class CheckoutForm(forms.ModelForm):

    PAYMENT_METHOD_CHOICES = [
        ('COD', 'Cash on Delivery'),
        ('RAZORPAY', 'Pay Online using Razorpay'),
    ]

    payment_method = forms.ChoiceField(
        choices=PAYMENT_METHOD_CHOICES,
        widget=forms.RadioSelect,
        initial='COD',
        label='Select Payment Method'
    )

    class Meta:
        model = Order

        fields = [
            'full_name',
            'phone_number',
            'address',
            'city',
            'state',
            'pincode',
        ]

        widgets = {
            'full_name': forms.TextInput(attrs={
                'placeholder': 'Enter your full name'
            }),

            'phone_number': forms.TextInput(attrs={
                'placeholder': 'Enter your phone number'
            }),

            'address': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Enter your delivery address'
            }),

            'city': forms.TextInput(attrs={
                'placeholder': 'Enter your city'
            }),

            'state': forms.TextInput(attrs={
                'placeholder': 'Enter your state'
            }),

            'pincode': forms.TextInput(attrs={
                'placeholder': 'Enter your PIN code'
            }),
        }
