from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from mail.models import Recipient, Mailing, Message
from mail.forms import RecipientForm, MessageForm, MailingForm


class Home(ListView):
    model = Recipient
    template_name = "home.html"
    context_object_name = "home"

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


