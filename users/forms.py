from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.password_validation import validate_password
from django.utils.translation import gettext_lazy as _

from .models import User


class UserRegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("first_name", "last_name", "username")
        labels = {
            "first_name": _("Имя"),
            "last_name": _("Фамилия"),
            "username": _("Имя пользователя"),
        }


class UserUpdateForm(forms.ModelForm):
    password1 = forms.CharField(
        label=_("Пароль"),
        widget=forms.PasswordInput,
        required=False,
        help_text=_("Оставьте пустым, чтобы не менять пароль"),
    )
    password2 = forms.CharField(
        label=_("Подтверждение пароля"),
        widget=forms.PasswordInput,
        required=False,
    )

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name")
        labels = {
            "username": _("Имя пользователя"),
            "first_name": _("Имя"),
            "last_name": _("Фамилия"),
        }

    def clean_password1(self):
        password1 = self.cleaned_data.get("password1")
        if password1:
            validate_password(password1, self.instance)
        return password1

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password1")
        p2 = cleaned_data.get("password2")
        if p1 or p2:
            if not p1:
                self.add_error("password1", "Введите пароль")
            if not p2:
                self.add_error("password2", "Подтвердите пароль")
            elif p1 and p1 != p2:
                self.add_error("password2", "Пароли не совпадают")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get("password1")
        if password:
            user.set_password(password)
        if commit:
            user.save()
        return user
