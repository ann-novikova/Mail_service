from django.core.validators import EmailValidator
from django.db import models

from users.models import User


class Recipient(models.Model):
    """Класс для получателя рассылки"""

    email = models.EmailField(unique=True, verbose_name="Почта", validators=[EmailValidator()])
    full_name = models.CharField(max_length=250, verbose_name="Ф. И. О.")
    comment = models.TextField(verbose_name="Комментарий", blank=True, null=True)
    owner = models.ForeignKey(User, verbose_name="Владелец", on_delete=models.CASCADE)

    def __str__(self):
        """Метод для строкового отображения"""
        return self.full_name

    class Meta:
        verbose_name = "получатель"
        verbose_name_plural = "получатели"
        ordering = ["full_name"]
        permissions = [
            ("can_all_view_recipients", "Просмотр всех получателей"),
            ("can_delete_recipient", "Удаление получателя"),
            ("can_create_recipient", "Добавление получателя"),
        ]


class Message(models.Model):
    """Класс для управления сообщениями"""

    subject = models.CharField(max_length=150, verbose_name="Почта")
    body = models.TextField(verbose_name="Тело письма")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания", null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Дата обновления")
    owner = models.ForeignKey(User, verbose_name="Владелец письма", on_delete=models.CASCADE)

    def __str__(self):
        """Метод для строкового отображения"""
        return self.subject

    class Meta:
        verbose_name = "cообщение"
        verbose_name_plural = "cообщения"
        ordering = ["subject"]
        permissions = [
            ("can_all_view_message", "Просмотр всех сообщений"),
            ("can_delete_message", "Удаление сообщения"),
            ("can_update_message", "Обновление сообщения"),
            ("can_create_message", "Добавление сообщения"),
        ]


class Mailing(models.Model):
    """Класс для управления рассылками"""

    CREATED = "Создана"
    STARTED = "Запущена"
    PAUSED = "Приостановлена"
    COMPLETED = "Завершена"

    STATUS_CHOICES = [
        (CREATED, "Создана"),
        (STARTED, "Запущена"),
        (PAUSED, "Приостановлена"),
        (COMPLETED, "Завершена"),
    ]

    mail_start = models.DateTimeField()
    mail_end = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=CREATED, verbose_name="Статус")
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name="рассылка")
    recipients = models.ManyToManyField(Recipient, verbose_name="Получатели сообщения")
    owner = models.ForeignKey(User, verbose_name="Владелец рассылки", on_delete=models.CASCADE)

    def __str__(self):
        """Метод для строкового отображения"""
        return self.status

    class Meta:
        verbose_name = "рассылка"
        verbose_name_plural = "рассылки"
        ordering = ["status"]
        permissions = [
            ("can_all_view_mailing", "Просмотр всех рассылок"),
            ("can_delete_mailing", "Удаление рассылки"),
            ("can_update_mailing", "Обновление рассылки"),
            ("can_create_mailing", "Добавление рассылки"),
            ("can_toggle_mailing_status", "Может менять статус рассылки (активна/приостановлена)"),
        ]


class MailAttempt(models.Model):
    """Класс для отслеживания попыток рассылки"""

    SUCCESS = "Успешно"
    FAIL = "Не успешно"

    STATUS_ATTEMPT_CHOICES = [
        (SUCCESS, "Успешно"),
        (FAIL, "Не успешно"),
    ]

    attempt_datetime = models.DateTimeField(auto_now_add=True, verbose_name="Дата и время попытки")
    attempt_status = models.CharField(
        max_length=10, choices=STATUS_ATTEMPT_CHOICES, default=FAIL, verbose_name="Статус"
    )
    post_response = models.TextField(verbose_name="Ответ почтового сервера", null=True, blank=True)
    mailing = models.ForeignKey(Mailing, on_delete=models.CASCADE, related_name="mail_attempts", null=True, blank=True)
    recipient = models.ForeignKey(
        Recipient, on_delete=models.CASCADE, verbose_name="Получатель", null=True, blank=True
    )

    class Meta:
        verbose_name = "попытка рассылки"
        verbose_name_plural = "попытки рассылки"
        ordering = ["attempt_datetime", "post_response"]

    def __str__(self):
        """Метод для строкового отображения"""
        return self.attempt_status
