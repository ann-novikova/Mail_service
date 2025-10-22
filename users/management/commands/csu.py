from django.core.management import BaseCommand

from users.models import User


class Command(BaseCommand):
    """Класс для создания суперпользователя"""

    def handle(self, *args, **options):
        """Метод для создания суперпользователя"""
        user = User.objects.create(email="ani4kafrolova@gmail.com")
        user.set_password("12345")
        user.is_active = True
        user.is_staff = True
        user.is_superuser = True
        user.save()
