from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(choices=User.ROLE_CHOICES, widget=forms.RadioSelect)
    preferred_categories = forms.MultipleChoiceField(
        choices=User.CATEGORY_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'role', 'preferred_categories']


class ProfileEditForm(forms.ModelForm):
    preferred_categories = forms.MultipleChoiceField(
        choices=User.CATEGORY_CHOICES,
        widget=forms.CheckboxSelectMultiple,
        required=False,
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'bio', 'avatar', 'role', 'preferred_categories']

    def clean_preferred_categories(self):
        return self.cleaned_data.get('preferred_categories', [])


class DailyCommitmentForm(forms.Form):
    count_goal = forms.IntegerField(min_value=1, max_value=10, label="How many challenges today?")
