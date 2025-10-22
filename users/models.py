from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    """Кастомная модель пользователя"""

    username = None
    email = models.EmailField(unique=True, verbose_name="Email")
    token = models.TextField(verbose_name="Токен")

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        """Метод строкового отображения пользователя по почте"""
        return self.email
