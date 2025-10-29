from django.urls import path

from mail.apps import MailConfig
from mail.views import (
    Home,
    MailingCreateView,
    MailingDeleteView,
    MailingListView,
    MailingUpdateView,
    MessageCreateView,
    MessageDeleteView,
    MessageListView,
    MessageUpdateView,
    RecipientCreate,
    RecipientDelete,
    RecipientDetail,
    RecipientListView,
    RecipientUpdate,
)

app_name = MailConfig.name


urlpatterns = [
    path("home/", Home.as_view(), name="home"),
    path("recipients/", RecipientListView.as_view(), name="recipient_list"),
    path("recipients/<int:pk>/", RecipientDetail.as_view(), name="recipient_details"),
    path("recipients/<int:pk>/update/", RecipientUpdate.as_view(), name="recipient_update"),
    path("recipients/create/", RecipientCreate.as_view(), name="recipient_create"),
    path("recipients/<int:pk>/delete/", RecipientDelete.as_view(), name="recipient_delete"),
    path("message/", MessageListView.as_view(), name="message"),
    path("create_message/", MessageCreateView.as_view(), name="create_message"),
    path("update_message/<int:pk>/", MessageUpdateView.as_view(), name="update_message"),
    path("delete_message/<int:pk>/", MessageDeleteView.as_view(), name="delete_message"),
    path("mailing/", MailingListView.as_view(), name="mailing"),
    path("create_mailing/", MailingCreateView.as_view(), name="create_mailing"),
    path("update_mailing/<int:pk>/", MailingUpdateView.as_view(), name="update_mailing"),
    path("delete_mailing/<int:pk>/", MailingDeleteView.as_view(), name="delete_mailing"),
]
