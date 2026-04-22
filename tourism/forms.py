from django import forms
from django.contrib.auth.models import User
import re
from django.utils import timezone
from .models import Enquiry


class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Password')
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Confirm Password')

    class Meta:
        model = User
        fields = ['username', 'first_name', 'email', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'pattern': '[A-Za-z]+',
            'title': 'Only letters allowed',
            'required': True
        })
        self.fields['first_name'].widget.attrs.update({
            'pattern': '[A-Za-z]+',
            'title': 'Only letters allowed',
            'required': True
        })
        self.fields['email'].widget.attrs.update({
            'type': 'email',
            'required': True
        })
        self.fields['password'].widget.attrs.update({
            'pattern': '^(?=.*[a-z])(?=.*[A-Z])(?=.*\\d)(?=.*[!@#$%^&*(),.?":{}|<>]).{8,}$',
            'title': 'At least 1 uppercase, 1 lowercase, 1 digit, 1 special character, min 8 chars',
            'required': True
        })
        self.fields['confirm_password'].widget.attrs.update({
            'required': True
        })

    def clean_username(self):
        username = self.cleaned_data['username']
        if not re.match(r'^[A-Za-z]+$', username):
            raise forms.ValidationError("Username should contain only letters.")
        return username

    def clean_first_name(self):
        first_name = self.cleaned_data['first_name']
        if not re.match(r'^[A-Za-z]+$', first_name):
            raise forms.ValidationError("First name should contain only letters.")
        return first_name

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if not re.search(r'[A-Z]', password):
            raise forms.ValidationError("Password must contain at least one uppercase letter.")
        if not re.search(r'[a-z]', password):
            raise forms.ValidationError("Password must contain at least one lowercase letter.")
        if not re.search(r'\d', password):
            raise forms.ValidationError("Password must contain at least one digit.")
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
            raise forms.ValidationError("Password must contain at least one special character.")
        if len(password) < 8:
            raise forms.ValidationError("Password must be at least 8 characters long.")
        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and confirm_password and password != confirm_password:
            self.add_error('confirm_password', "Passwords do not match.")


class EnquiryForm(forms.ModelForm):
    class Meta:
        model = Enquiry
        fields = ['name', 'email', 'phone', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'pattern': '[A-Za-z ]+', 'title': 'Only letters allowed'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'title': 'Enter a valid email address'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'pattern': '[0-9]{10}', 'title': 'Enter a 10-digit phone number'}),
            'message': forms.Textarea(attrs={'class': 'form-control'}),
        }

    def clean_name(self):
        name = self.cleaned_data['name']
        if not re.match(r'^[A-Za-z ]+$', name):
            raise forms.ValidationError("Name should contain only letters and spaces.")
        return name

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if not re.match(r'^\d{10}$', phone):
            raise forms.ValidationError("Phone number must be exactly 10 digits.")
        return phone

    def clean_email(self):
        email = self.cleaned_data['email']
        if '@' not in email:
            raise forms.ValidationError("Enter a valid email address containing '@'.")
        return email


class BookingForm(forms.Form):
    PAYMENT_CHOICES = [
        ('razorpay', 'Razorpay'),
        ('upi', 'UPI'),
        ('card', 'Card'),
    ]

    travel_date = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        label='Select Travel Date'
    )
    number_of_people = forms.IntegerField(
        min_value=1,
        max_value=25,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Number of People'}),
        label='Number of People'
    )
    name = forms.CharField(
        max_length=120,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'})
    )
    phone = forms.CharField(
        max_length=15,
        widget=forms.TextInput(
            attrs={
                'class': 'form-control',
                'placeholder': 'Phone Number',
                'pattern': r'[0-9]{10,15}',
                'title': 'Enter 10 to 15 digits',
            }
        )
    )
    payment_method = forms.ChoiceField(
        choices=PAYMENT_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'payment-option'}),
        label='Payment Method'
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['travel_date'].widget.attrs['min'] = timezone.localdate().isoformat()

    def clean_name(self):
        name = self.cleaned_data['name']
        if not re.match(r'^[A-Za-z ]+$', name):
            raise forms.ValidationError("Name should contain only letters and spaces.")
        return name.strip()

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if not re.match(r'^\d{10,15}$', phone):
            raise forms.ValidationError("Phone number must be 10 to 15 digits.")
        return phone

    def clean_travel_date(self):
        travel_date = self.cleaned_data['travel_date']
        if travel_date < timezone.localdate():
            raise forms.ValidationError("Travel date cannot be in the past.")
        return travel_date
