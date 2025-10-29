from django import forms

from .models import Mailing, Message, Recipient


class RecipientForm(forms.ModelForm):
    """Класс для создания и изменения получателя"""

    class Meta:
        model = Recipient
        fields = ["email", "full_name", "comment"]


class MessageForm(forms.ModelForm):
    """Класс для создания и изменения сообщения"""

    class Meta:
        model = Message
        fields = ["subject", "body"]


class MailingForm(forms.ModelForm):
    """Класс для создания и изменения рассылки"""

    class Meta:
        model = Mailing
        fields = ["mail_start", "mail_end", "status", "message", "recipients"]
