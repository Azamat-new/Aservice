from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from .models import Profile, Review, ChatMessage, Order

User = get_user_model()


class RegisterForm(UserCreationForm):
    email = forms.EmailField(label='Email', widget=forms.EmailInput(attrs={'class': 'form-control'}))
    role = forms.ChoiceField(
        label='Роль',
        choices=Profile.Role.choices,
        widget=forms.RadioSelect,
    )
    passport_scan = forms.ImageField(
        label='Скан паспорта',
        required=False,
        help_text='Обязательно для исполнителей',
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name in ('username', 'first_name', 'last_name', 'password1', 'password2'):
            self.fields[field_name].widget.attrs['class'] = 'form-control'

    def clean(self):
        cleaned = super().clean()
        role = cleaned.get('role')
        passport = cleaned.get('passport_scan')
        if role == Profile.Role.EXECUTOR and not passport:
            self.add_error('passport_scan', 'Для исполнителя необходимо загрузить скан паспорта.')
        return cleaned


class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Имя пользователя'})
        self.fields['password'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Пароль'})


class ProfileEditForm(forms.ModelForm):
    first_name = forms.CharField(label='Имя', max_length=150, required=False,
                                 widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(label='Фамилия', max_length=150, required=False,
                                widget=forms.TextInput(attrs={'class': 'form-control'}))

    class Meta:
        model = Profile
        fields = ('bio', 'avatar')
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ('score', 'comment')
        widgets = {
            'score': forms.RadioSelect(choices=[(i, f'{i}') for i in range(1, 6)]),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3,
                                              'placeholder': 'Ваш комментарий…'}),
        }


class ChatMessageForm(forms.ModelForm):
    class Meta:
        model = ChatMessage
        fields = ('text', 'file')
        widgets = {
            'text': forms.TextInput(attrs={'placeholder': 'Введите сообщение…', 'autocomplete': 'off'}),
        }


class TopUpForm(forms.Form):
    amount = forms.DecimalField(
        label='Сумма пополнения',
        min_value=1,
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '1000'}),
    )
