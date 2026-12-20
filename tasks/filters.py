import django_filters
from django import forms
from django.contrib.auth import get_user_model

from labels.models import Label
from statuses.models import Status

from .models import Task

User = get_user_model()


class TaskFilter(django_filters.FilterSet):
    status = django_filters.ModelChoiceFilter(
        queryset=Status.objects.all(),
        label="Статус",
        empty_label="Не выбрано",
    )
    assignee = django_filters.ModelChoiceFilter(
        queryset=User.objects.all(),
        label="Исполнитель",
        empty_label="Не выбрано",
    )
    labels = django_filters.ModelChoiceFilter(
        queryset=Label.objects.all(),
        label="Метка",
        empty_label="Не выбрано",
    )
    own = django_filters.BooleanFilter(
        method="filter_own",
        label="Только свои задачи",
        widget=forms.CheckboxInput,
    )

    class Meta:
        model = Task
        fields = ["status", "assignee", "labels"]

    def filter_own(self, queryset, name, value):
        if value:
            return queryset.filter(author=self.request.user)
        return queryset
