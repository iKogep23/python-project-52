from django.db import models


class Label(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Имя")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
    def delete(self, *args, **kwargs):
        if self.task_set.exists():
            raise models.ProtectedError("Невозможно удалить метку", [self])
        return super().delete(*args, **kwargs)
