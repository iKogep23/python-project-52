from django.test import TestCase
from django.urls import reverse

from labels.models import Label
from statuses.models import Status
from users.models import User

from .models import Task


class TaskCRUDTest(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            username="user1", password="Test-Password123!"
        )
        self.user2 = User.objects.create_user(
            username="user2", password="Test-Password123!"
        )
        self.status = Status.objects.create(name="Новый")
        self.client.login(username="user1", password="Test-Password123!")

        self.task = Task.objects.create(
            name="Тестовая задача", status=self.status, author=self.user1
        )
        self.task_data = {
            "name": "Новая задача",
            "status": self.status.pk,
            "description": "Описание",
        }

    def test_task_create(self):
        response = self.client.post(
            reverse("task_create"), data=self.task_data, follow=True
        )
        self.assertRedirects(response, reverse("task_list"))
        self.assertContains(response, "Задача успешно создана")
        # Проверяем, что автор установился автоматически
        task = Task.objects.get(name="Новая задача")
        self.assertEqual(task.author, self.user1)

    def test_task_update(self):
        response = self.client.post(
            reverse("task_update", args=[self.task.pk]),
            data={"name": "Обновленная", "status": self.status.pk},
            follow=True,
        )
        self.assertRedirects(response, reverse("task_list"))
        self.assertContains(response, "Задача успешно изменена")
        self.task.refresh_from_db()
        self.assertEqual(self.task.name, "Обновленная")

    def test_task_delete_by_author(self):
        response = self.client.post(
            reverse("task_delete", args=[self.task.pk]), follow=True
        )
        self.assertRedirects(response, reverse("task_list"))
        self.assertContains(response, "Задача успешно удалена")
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())

    def test_task_delete_by_other_forbidden(self):
        self.client.login(username="user2", password="Test-Password123!")
        response = self.client.post(
            reverse("task_delete", args=[self.task.pk]), follow=True
        )
        self.assertRedirects(response, reverse("task_list"))
        self.assertContains(response, "Задачу может удалить только ее автор")
        # Задача должна остаться в базе
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())

    def test_user_delete_protected(self):
        # Проверяем, что нельзя удалить пользователя, у которого есть задачи
        response = self.client.post(
            reverse("user_delete", args=[self.user1.pk]), follow=True
        )
        self.assertRedirects(response, reverse("user_list"))
        self.assertContains(response, "Невозможно удалить пользователя")
        self.assertTrue(User.objects.filter(pk=self.user1.pk).exists())


class TaskFilterTest(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(
            username="user1", password="Test-Password123!"
        )
        self.user2 = User.objects.create_user(
            username="user2", password="Test-Password123!"
        )
        self.status_new = Status.objects.create(name="Новый")
        self.status_done = Status.objects.create(name="Завершен")
        self.label = Label.objects.create(name="Баг")

        self.task1 = Task.objects.create(
            name="Задача 1",
            status=self.status_new,
            author=self.user1,
            assignee=self.user1,
        )
        self.task2 = Task.objects.create(
            name="Задача 2",
            status=self.status_done,
            author=self.user2,
            assignee=self.user2,
        )
        self.task1.labels.add(self.label)

        self.client.login(username="user1", password="Test-Password123!")

    def test_filter_by_status(self):
        response = self.client.get(reverse("task_list"), {"status": self.status_new.pk})
        self.assertContains(response, "Задача 1")
        self.assertNotContains(response, "Задача 2")

    def test_filter_by_assignee(self):
        response = self.client.get(reverse("task_list"), {"assignee": self.user1.pk})
        self.assertContains(response, "Задача 1")
        self.assertNotContains(response, "Задача 2")

    def test_filter_by_label(self):
        response = self.client.get(reverse("task_list"), {"labels": self.label.pk})
        self.assertContains(response, "Задача 1")
        self.assertNotContains(response, "Задача 2")

    def test_filter_own_tasks(self):
        # user1 залогинен, own=on должен показать только его задачи
        response = self.client.get(reverse("task_list"), {"own": "on"})
        self.assertContains(response, "Задача 1")
        self.assertNotContains(response, "Задача 2")

    def test_filter_own_tasks_unchecked(self):
        # Без own — видны все задачи
        response = self.client.get(reverse("task_list"))
        self.assertContains(response, "Задача 1")
        self.assertContains(response, "Задача 2")
