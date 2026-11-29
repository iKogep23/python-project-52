from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.utils.translation import gettext_lazy as _
from .models import User


class UserRegisterForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name")
        labels = {
            "username": _("Имя пользователя"),
            "first_name": _("Имя"),
            "last_name": _("Фамилия"),
        }


class UserUpdateForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name")
        labels = {
            "username": _("Имя пользователя"),
            "first_name": _("Имя"),
            "last_name": _("Фамилия"),
        }
