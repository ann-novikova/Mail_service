from django.urls import path

from mail.apps import MailConfig
from mail.views import (RecipientCreate, RecipientDelete, RecipientDetail, RecipientUpdate, RecipientListView, Home,
                        MessageListView, MessageCreateView, MessageUpdateView, MessageDeleteView)

app_name = MailConfig.name


urlpatterns = [
    path("home/", Home.as_view(), name="home"),
    path("recipients/", RecipientListView.as_view(), name="recipient_list"),
    path("recipients/<int:pk>/", RecipientDetail.as_view(), name="recipient_details"),
    path("recipients/<int:pk>/update/", RecipientUpdate.as_view(), name="recipient_update"),
    path("recipients/create/", RecipientCreate.as_view(), name="recipient_create"),
    path("recipients/<int:pk>/delete/", RecipientDelete.as_view(), name="recipient_delete"),
    path("message/", MessageListView.as_view(), name="message"),
    path("create_message", MessageCreateView.as_view(), name="create_message"),
    path("update_message/<int:pk>", MessageUpdateView.as_view(), name="update_message"),
    path("delete_message/<int:pk>", MessageDeleteView.as_view(), name="delete_message"),
]