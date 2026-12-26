from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import ProtectedError
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import UserRegisterForm, UserUpdateForm
from .models import User


class UserListView(ListView):
    model = User
    template_name = "users/user_list.html"
    context_object_name = "users"


class UserCreateView(SuccessMessageMixin, CreateView):
    model = User
    form_class = UserRegisterForm
    template_name = "users/user_create.html"
    success_url = reverse_lazy("login")
    success_message = "Пользователь успешно зарегистрирован"


class UserUpdateView(
    LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, UpdateView
):
    model = User
    form_class = UserUpdateForm
    template_name = "users/user_update.html"
    success_url = reverse_lazy("user_list")
    success_message = "Пользователь успешно изменен"

    def form_valid(self, form):
        response = super().form_valid(form)
        if form.cleaned_data.get("password1"):
            update_session_auth_hash(self.request, self.object)
        return response

    def test_func(self):
        return self.request.user.pk == self.kwargs["pk"]

    def handle_no_permission(self):
        # Если пользователь не залогинен, то отдаем работу LoginRequiredMixin
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()

        # Если залогинен, но это чужой профиль
        messages.error(self.request, "У вас нет прав для изменения")
        return redirect("user_list")


class UserDeleteView(
    LoginRequiredMixin, UserPassesTestMixin, SuccessMessageMixin, DeleteView
):
    model = User
    template_name = "users/user_delete.html"
    success_url = reverse_lazy("user_list")
    success_message = "Пользователь успешно удален"

    def post(self, request, *args, **kwargs):
        try:
            return super().post(request, *args, **kwargs)
        except ProtectedError:
            messages.error(request, "Невозможно удалить пользователя")
            return redirect("user_list")

    def test_func(self):
        return self.request.user.pk == self.kwargs["pk"]

    def handle_no_permission(self):
        # Если пользователь не залогинен, то отдаем работу LoginRequiredMixin
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()

        # Если залогинен, но это чужой профиль
        messages.error(self.request, "У вас нет прав для изменения")
        return redirect("user_list")


class CustomLoginView(LoginView):
    template_name = "users/login.html"

    def form_valid(self, form):
        messages.success(self.request, "Вы залогинены")
        return super().form_valid(form)


class CustomLogoutView(LogoutView):
    def post(self, request, *args, **kwargs):
        messages.success(request, "Вы разлогинены")
        return super().post(request, *args, **kwargs)
