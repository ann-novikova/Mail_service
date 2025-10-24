from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from mail.models import Recipient, Mailing, Message
from mail.forms import RecipientForm, MessageForm, MailingForm
from mail.services import send_mailing_emails


class Home(TemplateView):
    template_name = "home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['recipient_list'] = Recipient.objects.all()
        context['active_mailing_count'] = Mailing.objects.filter(
            status='started').count()
        context['total_mailing_count'] = Mailing.objects.count()
        return context

class RecipientListView(ListView):
    model = Recipient
    template_name = "recipient_list.html"
    context_object_name = "recipient_list"


class RecipientDetail(DetailView):
    model = Recipient
    template_name = "recipient_details.html"
    context_object_name = "recipient"


class RecipientCreate(CreateView):
    model = Recipient
    form_class = RecipientForm
    template_name = "recipient_form.html"
    success_url = reverse_lazy("mail:recipient_list")


class RecipientUpdate(UpdateView):
    model = Recipient
    form_class = RecipientForm
    template_name = "recipient_form.html"
    success_url = reverse_lazy("mail:recipient_list")


class RecipientDelete(DeleteView):
    model = Recipient
    template_name = "recipient_confirm_delete.html"
    success_url = reverse_lazy("mail:recipient_list")

@method_decorator(cache_page(60 * 15), name="dispatch")
class MessageListView(LoginRequiredMixin, ListView):
    model = Message
    template_name = "message.html"

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.has_perm("mail.can_all_view_message"):
            return Message.objects.all()
        return Message.objects.filter(owner=user.pk)


class MessageDeleteView(LoginRequiredMixin, DeleteView):
    model = Message
    template_name = "delete_message.html"
    success_url = reverse_lazy("mail:message")

    def delete(self, request, *args, **kwargs):
        user = self.request.user
        if user.is_superuser or user.has_perm("mail.can_delete_message"):
            return super().delete(request, *args, **kwargs)
        raise PermissionDenied


class MessageUpdateView(LoginRequiredMixin, UpdateView):
    model = Message
    form_class = MessageForm
    template_name = "update_message.html"
    success_url = reverse_lazy("mail:message")

    def form_valid(self, form):
        message = form.save(commit=False)
        user = self.request.user
        if (
            user.is_superuser
            or user.has_perm("mail.can_update_message")
            or message.owner == self.request.user
        ):
            message.save()
            return super().form_valid(form)
        raise PermissionDenied


class MessageCreateView(LoginRequiredMixin, CreateView):
    model = Message
    form_class = MessageForm
    template_name = "create_message.html"
    success_url = reverse_lazy("mail:message")

    def form_valid(self, form):
        message = form.save(commit=False)
        user = self.request.user
        if user.is_superuser or user.has_perm("mail.can_create_message"):
            message.owner = self.request.user
            message.save()
            return super().form_valid(form)
        raise PermissionDenied

class MailingListView(LoginRequiredMixin, ListView):
    """Контроллер для рендеринга списка товаров"""

    model = Mailing
    template_name = "mailing.html"
    context_object_name = "mailings"

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.has_perm("mail.can_all_view_mailing"):
            return Mailing.objects.all()
        return Mailing.objects.filter(owner=user.pk)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        mailings = context['mailings']
        for mailing in mailings:
            mailing.last_attempt = mailing.mail_attempts.order_by('-attempt_datetime').first()
        return context


class MailingCreateView(LoginRequiredMixin, CreateView):
    """Контроллер для создания товара"""

    model = Mailing
    form_class = MailingForm
    template_name = "create_mailing.html"
    success_url = reverse_lazy("mail:mailing")

    def form_valid(self, form):
        form.instance.owner = self.request.user

        if not (self.request.user.is_superuser or self.request.user.has_perm(
                "mail.can_create_mailing")):
            raise PermissionDenied
        response = super().form_valid(form)
        mailing = self.object
        send_mailing_emails(mailing.pk)
        return response


class MailingUpdateView(LoginRequiredMixin, UpdateView):
    """Контроллер для редактирования товара"""

    model = Mailing
    form_class = MailingForm
    template_name = "update_mailing.html"
    success_url = reverse_lazy("mail:mailing")

    def form_valid(self, form):
        mailing = form.save(commit=False)
        user = self.request.user

        if (
            user.is_superuser
            or user.has_perm("mail.can_update_mailing")
            or mailing.owner == self.request.user
        ):
            mailing.save()
            return super().form_valid(form)
        raise PermissionDenied


class MailingDeleteView(LoginRequiredMixin, DeleteView):
    """Контроллер для удаления рассылки"""

    model = Mailing
    template_name = "delete_mailing.html"
    success_url = reverse_lazy("mail:mailing")

    def delete(self, request, *args, **kwargs):
        user = self.request.user
        if user.is_superuser or user.has_perm("mail.can_delete_mailing"):
            return super().delete(request, *args, **kwargs)
        raise PermissionDenied

    class MailingListView(ListView):
        model = Mailing
        template_name = 'mailing.html'
        context_object_name = 'mailings'

        def get_queryset(self):
            return Mailing.objects.all().prefetch_related('mail_attempts')


