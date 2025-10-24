from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.forms import CheckboxInput

from users.models import User

class StyleFormMixin:
    """Класс для стилизации форм"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            existing = field.widget.attrs.get("class", "")
            if isinstance(field, forms.BooleanField) or isinstance(field.widget, CheckboxInput):
                field.widget.attrs["class"] = (existing + " form-check-input").strip()
            else:
                field.widget.attrs["class"] = (existing + " form-control").strip()

class UserRegistrationForm(StyleFormMixin, UserCreationForm):
    """Класс для регистрации и авторизации пользователей"""

    class Meta:
        model = User
        fields = ("email", "password1", "password2")



