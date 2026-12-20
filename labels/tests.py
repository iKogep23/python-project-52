from django.test import TestCase
from django.urls import reverse

from statuses.models import Status
from tasks.models import Task
from users.models import User

from .models import Label


class LabelCRUDTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser", password="Test-Password123!"
        )
        self.client.login(username="testuser", password="Test-Password123!")
        self.label = Label.objects.create(name="Баг")

    def test_label_create(self):
        response = self.client.post(
            reverse("label_create"), {"name": "Фича"}, follow=True
        )
        self.assertRedirects(response, reverse("label_list"))
        self.assertContains(response, "Метка успешно создана")
        self.assertTrue(Label.objects.filter(name="Фича").exists())

    def test_label_update(self):
        response = self.client.post(
            reverse("label_update", args=[self.label.pk]),
            {"name": "Ошибка"},
            follow=True,
        )
        self.assertRedirects(response, reverse("label_list"))
        self.assertContains(response, "Метка успешно изменена")
        self.label.refresh_from_db()
        self.assertEqual(self.label.name, "Ошибка")

    def test_label_delete(self):
        response = self.client.post(
            reverse("label_delete", args=[self.label.pk]), follow=True
        )
        self.assertRedirects(response, reverse("label_list"))
        self.assertContains(response, "Метка успешно удалена")
        self.assertFalse(Label.objects.filter(pk=self.label.pk).exists())

    def test_label_delete_protected(self):
        # Привязываем метку к задаче
        status = Status.objects.create(name="Новый")
        task = Task.objects.create(name="Задача", status=status, author=self.user)
        task.labels.add(self.label)

        # Пытаемся удалить метку
        response = self.client.post(
            reverse("label_delete", args=[self.label.pk]), follow=True
        )
        self.assertRedirects(response, reverse("label_list"))
        self.assertContains(response, "Невозможно удалить метку")
        self.assertTrue(Label.objects.filter(pk=self.label.pk).exists())

    def test_unauthenticated_access(self):
        self.client.logout()
        response = self.client.get(reverse("label_list"))
        self.assertRedirects(
            response, f"{reverse('login')}?next={reverse('label_list')}"
        )
