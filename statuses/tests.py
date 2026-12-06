from django.test import TestCase
from django.urls import reverse
from users.models import User
from .models import Status


class StatusCRUDTest(TestCase):
    def setUp(self):
        # Создаем тестового пользователя (доступ только для авторизованных)
        self.user = User.objects.create_user(username="testuser", password="Test-Password123!")
        
        # Логиним пользователя (имитация браузера)
        self.client.login(username="testuser", password="Test-Password123!")
        
        # Создаем тестовый статус для проверок
        self.status = Status.objects.create(name="Новый")

    # --- 1. ПРОСМОТР СПИСКА (Read) ---
    def test_status_list_view(self):
        response = self.client.get(reverse("status_list"))
        # Проверяем, что страница открылась успешно
        self.assertEqual(response.status_code, 200)
        # Проверяем, что на странице есть наш тестовый статус
        self.assertContains(response, "Новый")

    # --- 2. СОЗДАНИЕ (Create) ---
    def test_status_create(self):
        # Отправляем POST-запрос (как будто заполнили форму)
        response = self.client.post(reverse("status_create"), {"name": "В работе"}, follow=True)
        # После создания должен быть редирект на список статусов
        self.assertRedirects(response, reverse("status_list"))
        # Проверяем flash-сообщение
        self.assertContains(response, "Статус успешно создан")
        # Проверяем, что статус реально появился в базе
        self.assertTrue(Status.objects.filter(name="В работе").exists())

    # --- 3. ВАЛИДАЦИЯ УНИКАЛЬНОСТИ (Unique Validation) ---
    def test_status_create_unique_error(self):
        # Пытаемся создать статус с именем, которое уже существует ("Новый" из setUp)
        response = self.client.post(reverse("status_create"), {"name": "Новый"})
        # Страница не должна перезагружаться (код 200, а не 302)
        self.assertEqual(response.status_code, 200)
        # Проверяем, что форма вывела ошибку с текстом "уже существует" (или "already exists")
        # В русской локали Django это обычно "Статус с таким именем уже существует."
        self.assertContains(response, "уже существует")

    # --- 4. РЕДАКТИРОВАНИЕ (Update) ---
    def test_status_update(self):
        # Отправляем POST на URL редактирования конкретного статуса
        response = self.client.post(
            reverse("status_update", args=[self.status.pk]),
            {"name": "Завершен"},
            follow=True
        )
        self.assertRedirects(response, reverse("status_list"))
        self.assertContains(response, "Статус успешно изменен")
        
        # Обязательно берем свежие данные из БД
        self.status.refresh_from_db()
        self.assertEqual(self.status.name, "Завершен")

    # --- 5. УДАЛЕНИЕ (Delete) ---
    def test_status_delete(self):
        response = self.client.post(reverse("status_delete", args=[self.status.pk]), follow=True)
        self.assertRedirects(response, reverse("status_list"))
        self.assertContains(response, "Статус успешно удален")
        # Проверяем, что статуса больше нет в базе
        self.assertFalse(Status.objects.filter(pk=self.status.pk).exists())

    # --- 6. ДОСТУП НЕАВТОРИЗОВАННЫХ (Access Control) ---
    def test_unauthenticated_access(self):
        # Разлогиниваемся
        self.client.logout()
        response = self.client.get(reverse("status_list"))
        
        # LoginRequiredMixin должен перенаправить на /login/?next=/statuses/
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('status_list')}"
        )

    # --- 7. ЗАЩИТА ОТ УДАЛЕНИЯ (ProtectedError) ---
    # ВНИМАНИЕ: Этот тест пока закомментирован, так как модели Task еще нет!
    # Мы раскомментируем и допишем его, когда перейдем к шагу "Задачи".
    # def test_status_delete_protected(self):
    #     # Создаем задачу, привязанную к статусу self.status
    #     # Task.objects.create(name="Тестовая задача", status=self.status)
    #     response = self.client.post(reverse("status_delete", args=[self.status.pk]), follow=True)
    #     self.assertRedirects(response, reverse("status_list"))
    #     self.assertContains(response, "Невозможно удалить статус")
    #     self.assertTrue(Status.objects.filter(pk=self.status.pk).exists())
