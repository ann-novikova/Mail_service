import logging

from django.core.mail import send_mail

from config.settings import EMAIL_HOST_USER

from .models import MailAttempt, Mailing

logger = logging.getLogger(__name__)


def send_mailing_emails(mailing_pk: int):
    """
    Функция для отправки сообщений по рассылке и записи результатов.
    """
    mailing = Mailing.objects.get(pk=mailing_pk)

    if mailing.status in [Mailing.COMPLETED, Mailing.PAUSED]:
        logger.warning(f"Рассылка {mailing.pk} уже завершена или приостановлена, отправка не будет произведена.")
        return

    mailing.status = Mailing.STARTED
    mailing.save()

    success_count = 0
    error_count = 0

    for recipient in mailing.recipients.all():
        if not mailing.status == "COMPLETED" or mailing.status == "PAUSED":
            try:
                send_mail(
                    subject=mailing.message.subject,
                    message=mailing.message.body,
                    recipient_list=[recipient.email],
                    from_email=EMAIL_HOST_USER,
                )
                status = MailAttempt.SUCCESS
                post_response = "Письмо успешно отправлено."
                logger.info(f"Успешно отправлено письмо {recipient.email}")
                success_count += 1
            except Exception as e:
                status = MailAttempt.FAIL
                post_response = f"Ошибка при отправке письма: {e}"
                logger.error(f"Не удалось отправить письмо {recipient.email}: {e}")
                error_count += 1

    MailAttempt.objects.create(
        mailing=mailing,
        recipient=recipient,
        attempt_status=status,
        post_response=post_response,
    )

    if success_count + error_count == mailing.recipients.count() or mailing.status == Mailing.PAUSED:
        mailing.status = Mailing.COMPLETED
        mailing.save()
        logger.info(f"Рассылка {mailing.pk} завершена. Успешно: {success_count}, Ошибок: {error_count}")
    else:
        logger.warning(
            f"Рассылка {mailing.pk} не завершена полностью. Успешно: {success_count}, Ошибок: {error_count}"
        )

    return (success_count, error_count)
