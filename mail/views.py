from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from mail.forms import MailingForm, MessageForm, RecipientForm
from mail.models import Mailing, Message, Recipient
from mail.services import send_mailing_emails


class Home(TemplateView):
    """Контроллер для просмотра статистики рассылок"""

    template_name = "mail/home.html"

    def get_context_data(self, **kwargs):
        user = self.request.user
        context = super().get_context_data(**kwargs)
        context["recipient_list"] = Recipient.objects.filter(owner=user.pk)
        context["active_mailing_count"] = Mailing.objects.filter(owner=user.pk).filter(status="started").count()
        context["total_mailing_count"] = Mailing.objects.filter(owner=user.pk).count()
        return context


class RecipientListView(ListView):
    """Контроллер для просмотра списка получателей"""

    model = Recipient
    template_name = "mail/recipient_list.html"
    context_object_name = "recipient_list"

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.has_perm("mail.can_all_view_recipients"):
            return Recipient.objects.all()
        return Recipient.objects.filter(owner=user.pk)


class RecipientDetail(DetailView):
    """Контроллер для просмотра деталей получателя"""

    model = Recipient
    template_name = "mail/recipient_details.html"
    context_object_name = "recipient"


class RecipientCreate(CreateView):
    """Контроллер для создания нового получателя"""

    model = Recipient
    form_class = RecipientForm
    template_name = "mail/recipient_form.html"
    success_url = reverse_lazy("mail:recipient_list")

    def form_valid(self, form):
        """Метод для контроля прав создания получателя"""
        recipient = form.save(commit=False)
        user = self.request.user
        if user.is_superuser or user.has_perm("recipients.can_create_recipient"):
            recipient.owner = user
            recipient.save()
            return super().form_valid(form)
        raise PermissionDenied


class RecipientUpdate(UpdateView):
    """Контроллер для редактирования получателя"""

    model = Recipient
    form_class = RecipientForm
    template_name = "mail/recipient_form.html"
    success_url = reverse_lazy("mail:recipient_list")

    def get_form_class(self):
        """Метод для контроля прав редактирования получателя"""
        user = self.request.user
        if user == self.object.owner:
            return RecipientForm
        raise PermissionDenied


class RecipientDelete(DeleteView):
    """Контроллер для удаления получателя"""

    model = Recipient
    template_name = "mail/recipient_confirm_delete.html"
    success_url = reverse_lazy("mail:recipient_list")

    def delete(self, request, *args, **kwargs):
        """Метод для контроля прав удаления получателя"""
        user = self.request.user
        if user.is_superuser or user.has_perm("recipients.can_delete_recipient"):
            return super().delete(request, *args, **kwargs)
        raise PermissionDenied


@method_decorator(cache_page(60 * 15), name="dispatch")
class MessageListView(LoginRequiredMixin, ListView):
    """Контроллер для просмотра списка сообщений"""

    model = Message
    template_name = "mail/message.html"

    def get_queryset(self):
        """Метод для контроля прав просмотра"""
        user = self.request.user
        if user.is_superuser or user.has_perm("mail.can_all_view_message"):
            return Message.objects.all()
        return Message.objects.filter(owner=user.pk)


class MessageDeleteView(LoginRequiredMixin, DeleteView):
    """Контроллер для удаления сообщений"""

    model = Message
    template_name = "mail/delete_message.html"
    success_url = reverse_lazy("mail:message")

    def delete(self, request, *args, **kwargs):
        """Метод для контроля прав удаления сообщений"""
        user = self.request.user
        if user.is_superuser or user.has_perm("mail.can_delete_message"):
            return super().delete(request, *args, **kwargs)
        raise PermissionDenied


class MessageUpdateView(LoginRequiredMixin, UpdateView):
    """Контроллер для реадктирования сообщений"""

    model = Message
    form_class = MessageForm
    template_name = "mail/update_message.html"
    success_url = reverse_lazy("mail:message")

    def form_valid(self, form):
        """Метод для контроля прав редактирования сообщений"""
        message = form.save(commit=False)
        user = self.request.user
        if user.is_superuser or user.has_perm("mail.can_update_message") or message.owner == self.request.user:
            message.save()
            return super().form_valid(form)
        raise PermissionDenied


class MessageCreateView(LoginRequiredMixin, CreateView):
    """Контроллер для создания сообщений"""

    model = Message
    form_class = MessageForm
    template_name = "mail/create_message.html"
    success_url = reverse_lazy("mail:message")

    def form_valid(self, form):
        """Метод для контроля прав создания сообщений"""
        message = form.save(commit=False)
        user = self.request.user
        if user.is_superuser or user.has_perm("mail.can_create_message"):
            message.owner = self.request.user
            message.save()
            return super().form_valid(form)
        raise PermissionDenied


class MailingListView(LoginRequiredMixin, ListView):
    """Контроллер для рендеринга списка рассылок"""

    model = Mailing
    template_name = "mail/mailing.html"
    context_object_name = "mailings"

    def get_queryset(self):
        """Метод для контроля прав просмотра списка рассылок"""
        user = self.request.user
        if user.is_superuser or user.has_perm("mail.can_all_view_mailing"):
            return Mailing.objects.all()
        return Mailing.objects.filter(owner=user.pk)

    def get_context_data(self, **kwargs):
        """Метод для просмотра статистики попыток рассылок"""
        context = super().get_context_data(**kwargs)
        mailings = context["mailings"]
        for mailing in mailings:
            mailing.last_attempt = mailing.mail_attempts.order_by("-attempt_datetime").first()
        return context


class MailingCreateView(LoginRequiredMixin, CreateView):
    """Контроллер для создания рассылки"""

    model = Mailing
    form_class = MailingForm
    template_name = "mail/create_mailing.html"
    success_url = reverse_lazy("mail:mailing")

    def form_valid(self, form):
        """Метод для контроля прав создания рассылок"""
        form.instance.owner = self.request.user

        if not (self.request.user.is_superuser or self.request.user.has_perm("mail.can_create_mailing")):
            raise PermissionDenied
        response = super().form_valid(form)
        mailing = self.object
        send_mailing_emails(mailing.pk)
        return response


class MailingUpdateView(LoginRequiredMixin, UpdateView):
    """Контроллер для редактирования рассылки"""

    model = Mailing
    form_class = MailingForm
    template_name = "mail/update_mailing.html"
    success_url = reverse_lazy("mail:mailing")

    def form_valid(self, form):
        """Метод для контроля прав средактирования рассылок"""
        mailing = form.save(commit=False)
        user = self.request.user

        if user.is_superuser or user.has_perm("mail.can_update_mailing") or mailing.owner == self.request.user:
            mailing.save()
            return super().form_valid(form)
        raise PermissionDenied


class MailingDeleteView(LoginRequiredMixin, DeleteView):
    """Контроллер для удаления рассылки"""

    model = Mailing
    template_name = "mail/delete_mailing.html"
    success_url = reverse_lazy("mail:mailing")

    def delete(self, request, *args, **kwargs):
        """Метод для контроля прав удаления рассылок"""
        user = self.request.user
        if user.is_superuser or user.has_perm("mail.can_delete_mailing"):
            return super().delete(request, *args, **kwargs)
        raise PermissionDenied


@login_required
@permission_required("mail.can_toggle_mailing_status", raise_exception=True)
def toggle_mailing_status(request, pk):
    """Метод для контроля прав приостановления рассылок"""
    mailing = get_object_or_404(Mailing, pk=pk)

    if mailing.status == Mailing.STARTED:
        mailing.status = Mailing.PAUSED
        messages.success(request, f"Рассылка '{mailing.pk}' приостановлена.")
    elif mailing.status == Mailing.PAUSED:
        mailing.status = Mailing.ACTIVE
        messages.success(request, f"Рассылка '{mailing.pk}' активирована.")
    else:
        messages.warning(
            request,
            f"Статус рассылки '{mailing.pk}' ({mailing.get_status_display()}) не может быть изменен таким образом.",
        )
        return redirect(reverse_lazy("mail:mailing"))

    mailing.save()
    return redirect(reverse_lazy("mail:mailing"))
