from django import forms
from .models import Listing, LostFound, RegisteredUser
from django.core.exceptions import ValidationError
from .models import Review
from django.core.validators import MaxLengthValidator
import datetime



class ListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = [
            'title', 'description', 'category', 'condition', 'tags', 'price',
            'pickup_location'
        ]

class LostFoundForm(forms.ModelForm):
    class Meta:
        model = LostFound
        fields = [
            'item_name', 'item_description',
            'found_date'
        ]
        widgets = {
            'found_date': forms.DateInput(
                attrs={
                    'type': 'date',
                    'min': '2024-01-01',  # adjust this if needed
                    'max': datetime.date.today().isoformat(),
                }
            )
        }

        def clean_found_date(self):
            date = self.cleaned_data.get('found_date')
            if date:
                if date < datetime.date(2024, 1, 1):
                    raise ValidationError("Date cannot be before Jan 1, 2024.")
                if date > datetime.date.today():
                    raise ValidationError("Date cannot be in the future.")
            return date

class SignupForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput,
        label="Password",
        validators=[MaxLengthValidator(128, message="Password must be 128 characters or fewer.")]
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput,
        label="Confirm Password"
    )

    agree_terms = forms.BooleanField(
        label="I agree to the Terms of Service",
        required=True
    )

    class Meta:
        model = RegisteredUser
        fields = [
            'username', 'email', 'bio',
            'account_type', 'profile_picture_path'
        ]

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm = cleaned_data.get("confirm_password")

        if password:
            if len(password) < 8:
                raise ValidationError("Password must be at least 8 characters.")
            if password != confirm:
                raise ValidationError("Passwords do not match.")

        return cleaned_data

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(choices=[(i, f"{i} Stars") for i in range(1, 6)]),
            'comment': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Optional comment...'}),
        }