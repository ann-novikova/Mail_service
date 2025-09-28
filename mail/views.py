from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from mail.models import Recipient
from mail.forms import RecipientForm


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


