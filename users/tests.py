from django.test import TestCase
from django.urls import reverse

from .models import User


class UserCRUDTest(TestCase):
    def setUp(self):
        # Создаем двух пользователей: одного для действий, второго для проверки прав
        self.user1 = User.objects.create_user(
            username="user1", password="Test-Password123!"
        )
        self.user2 = User.objects.create_user(
            username="user2", password="Test-Password123!"
        )

        # Данные для создания нового пользователя через форму
        self.user_data = {
            "username": "newuser",
            "first_name": "Иван",
            "last_name": "Иванов",
            "password1": "Test-Password123!",
            "password2": "Test-Password123!",
        }

    # --- 1. РЕГИСТРАЦИЯ (Create) ---
    def test_user_create(self):
        response = self.client.post(
            reverse("user_create"), data=self.user_data, follow=True
        )
        # После регистрации редирект на логин
        self.assertRedirects(response, reverse("login"))
        self.assertContains(response, "Пользователь успешно зарегистрирован")
        self.assertTrue(User.objects.filter(username="newuser").exists())

    # --- 2. ВХОД (Login) ---
    def test_user_login(self):
        # POST-запрос на страницу входа
        response = self.client.post(
            reverse("login"),
            {"username": "user1", "password": "Test-Password123!"},
            follow=True,
        )
        # После входа редирект на список пользователей
        self.assertRedirects(response, reverse("user_list"))
        self.assertContains(response, "Вы залогинены")

    # --- 3. ВЫХОД (Logout) ---
    def test_user_logout(self):
        self.client.login(username="user1", password="Test-Password123!")
        # Выход работает только через POST
        response = self.client.post(reverse("logout"), follow=True)
        # После выхода редирект на логин (LOGOUT_REDIRECT_URL = "login")
        self.assertRedirects(response, reverse("login"))
        self.assertContains(response, "Вы разлогинены")

    # --- 4. РЕДАКТИРОВАНИЕ СЕБЯ БЕЗ ПАРОЛЯ (Update Self) ---
    def test_user_update_self(self):
        self.client.login(username="user1", password="Test-Password123!")
        response = self.client.post(
            reverse("user_update", args=[self.user1.pk]),
            {"username": "user1_updated", "first_name": "Новое", "last_name": "Имя"},
            follow=True,
        )
        self.assertRedirects(response, reverse("user_list"))
        self.assertContains(response, "Пользователь успешно изменен")
        self.user1.refresh_from_db()
        self.assertEqual(self.user1.username, "user1_updated")

    # --- 5. РЕДАКТИРОВАНИЕ ЧУЖОГО ПРОФИЛЯ (Запрещено) ---
    def test_user_update_other_forbidden(self):
        self.client.login(username="user1", password="Test-Password123!")
        # user1 пытается отредактировать user2
        response = self.client.get(
            reverse("user_update", args=[self.user2.pk]), follow=True
        )
        # Должен быть редирект на список с сообщением об ошибке
        self.assertRedirects(response, reverse("user_list"))
        self.assertContains(response, "У вас нет прав для изменения")

    # --- 6. УДАЛЕНИЕ СЕБЯ (Delete Self) ---
    def test_user_delete_self(self):
        self.client.login(username="user1", password="Test-Password123!")
        response = self.client.post(
            reverse("user_delete", args=[self.user1.pk]), follow=True
        )
        self.assertRedirects(response, reverse("user_list"))
        self.assertContains(response, "Пользователь успешно удален")
        self.assertFalse(User.objects.filter(pk=self.user1.pk).exists())

    # --- 7. УДАЛЕНИЕ ЧУЖОГО ПРОФИЛЯ (Запрещено) ---
    def test_user_delete_other_forbidden(self):
        self.client.login(username="user1", password="Test-Password123!")
        response = self.client.get(
            reverse("user_delete", args=[self.user2.pk]), follow=True
        )
        self.assertRedirects(response, reverse("user_list"))
        self.assertContains(response, "У вас нет прав для изменения")

    # --- 8. ДОСТУП НЕАВТОРИЗОВАННЫХ К UPDATE/DELETE ---
    def test_unauthenticated_update_delete(self):
        # Без логина пытаемся открыть страницу редактирования
        response = self.client.get(reverse("user_update", args=[self.user1.pk]))
        # LoginRequiredMixin перенаправляет на /login/?next=...
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('user_update', args=[self.user1.pk])}",
        )

    # --- 9. СПИСОК ПОЛЬЗОВАТЕЛЕЙ ---
    def test_user_list_view(self):
        self.client.login(username="user1", password="Test-Password123!")
        response = self.client.get(reverse("user_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "user1")
        self.assertContains(response, "user2")

    # --- 10. РЕДАКТИРОВАНИЕ СВОЕГО ПАРОЛЯ (Update Password) ---
    def test_user_update_password(self):
        self.client.login(username="user1", password="Test-Password123!")
        response = self.client.post(
            reverse("user_update", args=[self.user1.pk]),
            {
                "username": "user1",
                "first_name": "Иван",
                "last_name": "Иванов",
                "password1": "New-Password123!",
                "password2": "New-Password123!",
            },
            follow=True,
        )
        self.assertRedirects(response, reverse("user_list"))
        self.assertContains(response, "Пользователь успешно изменен")
        self.user1.refresh_from_db()
        self.assertTrue(self.user1.check_password("New-Password123!"))
