from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from .models import Review

class UserRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

class AdminRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    secret_key = forms.CharField(widget=forms.PasswordInput, label='Admin Secret Key')

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'secret_key']

    def clean_secret_key(self):
        key = self.cleaned_data.get('secret_key')
        if key != 'YOUR_SECRET_ADMIN_KEY':  # Змініть на ваш секретний ключ для адмінів
            raise forms.ValidationError('Невірний секретний ключ для адміна')
        return key

class CustomLoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-input'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-input'}))

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Ваш відгук...'}),
        }
