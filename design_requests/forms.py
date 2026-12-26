
from django import forms
from .models import DesignRequest


class DesignRequestForm(forms.ModelForm):

    class Meta:
        model = DesignRequest

        fields = [
            'title',
            'description',
            'color_preferences',
            'material_preferences',
            'quantity',
            'budget',
            'reference_image',
            'special_instructions',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Enter your design name'
            }),

            'description': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Describe your desired tassel design'
            }),

            'color_preferences': forms.TextInput(attrs={
                'placeholder': 'Example: Pink, Gold, Maroon'
            }),

            'material_preferences': forms.TextInput(attrs={
                'placeholder': 'Example: Silk, Pearls, Beads'
            }),

            'quantity': forms.NumberInput(attrs={
                'min': 1
            }),

            'budget': forms.NumberInput(attrs={
                'min': 0.01,
                'step': 0.01,
                'placeholder': 'Enter your expected budget'
            }),

            'special_instructions': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Any additional requirements?'
            }),
        }
