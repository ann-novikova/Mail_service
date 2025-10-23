from django.core.mail import send_mail
from django.utils import timezone
import logging

from .models import Mailing, MailAttempt
from config.settings import EMAIL_HOST_USER

logger = logging.getLogger(__name__)


def send_mailing_emails(mailing_pk: int):
    """
    Функция для отправки сообщений по рассылке и записи результатов.

    Аргументы:
        mailing_pk (int): Первичный ключ объекта Mailing, который нужно отправить.
    """

    try:
        mailing = Mailing.objects.get(pk=mailing_pk)
    except Mailing.DoesNotExist:
        logger.error(f"Рассылка с ID {mailing_pk} не найдена.")
        return

    now = timezone.now()

    if mailing.status == Mailing.COMPLETED:
        logger.info(f"Рассылка {mailing.pk} уже завершена. Отправка пропущена.")
        return

    if now < mailing.mail_start:
        logger.info(f"Рассылка {mailing.pk} еще не началась. Запланирована на {mailing.mail_start}.")
        return

    if now > mailing.mail_end:
        if mailing.status != Mailing.COMPLETED:
            mailing.status = Mailing.COMPLETED
            mailing.save()
            logger.info(f"Время окончания рассылки {mailing.pk} истекло. Статус изменен на 'Завершена'.")
        return

    if mailing.status == Mailing.CREATED:
        mailing.status = Mailing.STARTED
        mailing.save()
        logger.info(f"Статус рассылки {mailing.pk} изменен с 'Создана' на 'Запущена'.")

    recipients = [mailing.recipients]
    if not recipients:
        logger.warning(f"У рассылки {mailing.pk} нет получателей. Отправка пропущена.")
        return


    logger.info(f"Начало отправки рассылки {mailing.pk} для {len(recipients)} клиентов.")


    for recipient in recipients:

        status = MailAttempt.FAIL
        server_response = ''
        try:
            send_mail(
                subject=mailing.message.subject,
                message=mailing.message.body,
                from_email=EMAIL_HOST_USER,
                recipient_list=[recipient.email],
                fail_silently=False,
            )
            status = MailAttempt.SUCCESS
            server_response = 'Email успешно отправлен.'
            logger.info(f"Успешно отправлено письмо для рассылки {mailing.pk} клиенту {recipient.email}")
        except Exception as e:
            status = MailAttempt.FAIL
            server_response = f"Неизвестная ошибка: {e}"
            logger.error(
                f"Неизвестная ошибка при отправке письма для рассылки {mailing.pk} клиенту {recipient.email}: {e}")
        finally:
            MailAttempt.objects.create(
                mailing=mailing,
                attempt_status=status,  #  Исправление 2: Используем attempt_status, а не status
                post_response=server_response
            )

    if now >= mailing.mail_end and mailing.status != Mailing.COMPLETED:
        mailing.status = Mailing.COMPLETED
        mailing.save()
        logger.info(f"Рассылка {mailing.pk} окончательно завершена по времени.")

    logger.info(f"Отправка рассылки {mailing.pk} завершена.")