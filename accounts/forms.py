import re
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegistrationForm(UserCreationForm):

    email = forms.EmailField(required=True)

    phone_number = forms.CharField(
        max_length=15,
        required=True
    )

    first_name = forms.CharField(
        max_length=150,
        required=True
    )

    last_name = forms.CharField(
        max_length=150,
        required=True
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            'username',
            'first_name',
            'last_name',
            'email',
            'phone_number',
            'password1',
            'password2',
        )

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account with this email already exists."
            )

        return email

    def clean_phone_number(self):
        phone = self.cleaned_data['phone_number'].strip()

        if not re.fullmatch(r'\+?[0-9]{10,15}', phone):
            raise forms.ValidationError(
                "Enter a valid phone number with 10 to 15 digits."
            )

        return phone

    def save(self, commit=True):
        user = super().save(commit=False)

        user.email = self.cleaned_data['email']
        user.phone_number = self.cleaned_data['phone_number']
        user.role = 'CUSTOMER'

        if commit:
            user.save()

        return user


class ProfileUpdateForm(forms.ModelForm):

    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'email',
            'phone_number',
            'profile_picture',
        ]

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()

        if User.objects.filter(email__iexact=email).exclude(
            pk=self.instance.pk
        ).exists():
            raise forms.ValidationError(
                "This email address is already in use."
            )

        return email

    def clean_phone_number(self):
        phone = self.cleaned_data['phone_number'].strip()

        if not re.fullmatch(r'\+?[0-9]{10,15}', phone):
            raise forms.ValidationError(
                "Enter a valid phone number with 10 to 15 digits."
            )

        return phone
