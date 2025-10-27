from django.contrib import admin

from .models import Mailing, Message, Recipient


@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    list_display = (
        "email",
        "full_name",
    )
    list_filter = ("full_name",)
    search_fields = (
        "full_name",
        "email",
    )


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = (
        "subject",
        "body",
        "owner",
    )
    list_filter = (
        "subject",
        "owner",
    )
    search_fields = (
        "subject",
        "owner",
    )


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = ("status",)
    list_filter = ("status",)
    search_fields = ("status",)
