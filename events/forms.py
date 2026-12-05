from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Rating, Profile


class ProfilePictureForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['picture']
class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, label='Email')
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'password1']
class RatingForm(forms.ModelForm):
    class Meta:
        model = Rating
        fields = ['event_id', 'event_name', 'score', 'comment']
        widgets = {
            'event_id': forms.HiddenInput(),
            'event_name': forms.HiddenInput(),
            'score': forms.Select(
                choices=[(i, f'{i} / 5') for i in range(1, 6)],
                attrs={'class': 'form-select'},
            ),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }