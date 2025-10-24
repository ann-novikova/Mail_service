from django.core.mail import send_mail
from datetime import datetime
import logging

from .models import Mailing, MailAttempt
from config.settings import EMAIL_HOST_USER

logger = logging.getLogger(__name__)


def send_mailing_emails(mailing_pk: int):
    """
    Функция для отправки сообщений по рассылке и записи результатов.
    """
    mailing = Mailing.objects.get(pk=mailing_pk)
    mailing.status = Mailing.STARTED
    mailing.save()
    for recipient in mailing.recipients.all():
        if not mailing.status == 'COMPLETED':
            try:
                send_mail(
                    subject=mailing.message.subject,
                    message=mailing.message.body,
                    recipient_list=[recipient.email],
                    from_email=EMAIL_HOST_USER,
                )
                status = MailAttempt.SUCCESS
                post_response = 'Письмо успешно отправлено.'
                logger.info(f"Успешно отправлено письмо {recipient.email}")
            except Exception as e:
                status = MailAttempt.FAIL
                post_response = f"Ошибка при отправке письма: {e}"
                logger.error(f"Не удалось отправить письмо {recipient.email}: {e}")

    MailAttempt.objects.create(
        mailing=mailing,
        attempt_status=status,
        post_response=post_response,
    )

    mailing.status = Mailing.COMPLETED
    mailing.save()
    logger.info(f"Рассылка {mailing.pk} завершена.")

