import secrets

from django.contrib import messages
from django.contrib.auth.decorators import login_not_required, login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import PasswordContextMixin
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.utils.decorators import method_decorator
from django.views.generic import CreateView, FormView, ListView

from config.settings import EMAIL_HOST_USER
from mail.models import Mailing

from .forms import UserRegistrationForm
from .models import User


class RegisterView(CreateView):
    """Контроллер для регистрации"""

    model = User
    form_class = UserRegistrationForm
    template_name = "register.html"
    success_url = reverse_lazy("users:login")

    def form_valid(self, form):
        """Переопределение метода валидации формы для отправки приветственного письма после регистрации"""
        user = form.save()
        user.is_active = False
        token = secrets.token_hex(16)
        user.token = token
        user.save()
        host = self.request.get_host()
        url = f"http://{host}/users/email-confirm/{token}/"
        send_mail(
            subject="Потдверждение почты",
            message=f"Привет, перейди по ссылке для подтверждения почты {url}",
            from_email=EMAIL_HOST_USER,
            recipient_list=[user.email],
        )
        return super().form_valid(form)


def email_verification(request, token):
    """Метод для подтверждения почты"""
    user = get_object_or_404(User, token=token)
    user.is_active = True
    user.save()
    return redirect(reverse("users:login"))


@method_decorator(login_not_required, name="dispatch")
class PasswordResetView(PasswordContextMixin, FormView):
    """Контроллер для восстановления пароля"""

    email_template_name = "password_reset_email.html"


class UserListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    """Контроллер для просмотра списка пользователей"""

    model = User
    template_name = "user_list.html"  # Создадим этот шаблон
    context_object_name = "users"

    def test_func(self):
        """Метод для контроля прав доступа к списку"""
        return self.request.user.groups.filter(name="manager").exists() or self.request.user.is_superuser

    def get_queryset(self):
        """Метод для выведения списка"""
        return User.objects.all().only("pk", "email", "first_name", "last_name", "is_active", "is_blocked")


@login_required
@permission_required("users.can_block_user", raise_exception=True)
def user_blocked(request, pk):
    """Метод для блокировки пользователя"""
    user = get_object_or_404(User, pk=pk)
    if user.is_superuser:
        messages.error(request, "Невозможно изменить статус суперпользователя.")
        return redirect(reverse_lazy("users:user_list"))

    user.is_active = not user.is_active
    user.save()

    if not user.is_active:
        Mailing.objects.filter(owner=user, status=Mailing.STARTED).update(status=Mailing.COMPLETED)
        messages.success(request, f"Пользователь {user.email} заблокирован. Активные рассылки приостановлены.")
    else:
        messages.success(request, f"Пользователь {user.email} разблокирован.")

    return redirect(reverse_lazy("users:user_list"))
