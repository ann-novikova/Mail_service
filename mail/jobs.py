import logging

from apscheduler.schedulers.background import BackgroundScheduler
from django.conf import settings
from django.core.mail import send_mail
from django_apscheduler import util
from django_apscheduler.jobstores import DjangoJobStore, register_events, register_job

from mail.models import MailAttempt, Mailing

logger = logging.getLogger(__name__)


@util.close_old_connections
def send_mailing_emails_task():
    """
    Периодическая задача для отправки активных рассылок.
    """
    logger.info("Запуск задачи: send_mailing_emails_task")

    try:
        mailings_to_process = Mailing.objects.filter(status__in=[Mailing.CREATED, Mailing.STARTED])

        if not mailings_to_process.exists():
            logger.info("Нет активных рассылок для отправки в данный момент.")
            return

        for mailing in mailings_to_process:
            logger.info(f"Начало обработки рассылки {mailing.pk}: {mailing.message.subject}")

            if mailing.status == Mailing.CREATED:
                mailing.status = Mailing.STARTED
                mailing.save()
                logger.info(f"Статус рассылки {mailing.pk} изменен на STARTED.")

            current_success_count = 0
            current_error_count = 0
            total_recipients_in_mailing = mailing.recipients.count()

            for recipient in mailing.recipients.all():
                if mailing.status in [Mailing.COMPLETED, Mailing.PAUSED]:
                    logger.warning(
                        f"Рассылка {mailing.pk} приостановлена или завершена во время выполнения, прерываем отправку."
                    )
                    break
                try:
                    send_mail(
                        subject=mailing.message.subject,
                        message=mailing.message.body,
                        recipient_list=[recipient.email],
                        from_email=settings.EMAIL_HOST_USER,
                    )
                    status = MailAttempt.SUCCESS
                    post_response = "Письмо успешно отправлено."
                    logger.info(f"Успешно отправлено письмо {recipient.email} для рассылки {mailing.pk}")
                    current_success_count += 1
                except Exception as e:
                    status = MailAttempt.FAIL
                    post_response = f"Ошибка при отправке письма: {e}"
                    logger.error(f"Не удалось отправить письмо {recipient.email} для рассылки {mailing.pk}: {e}")
                    current_error_count += 1

                MailAttempt.objects.create(
                    mailing=mailing,
                    recipient=recipient,
                    attempt_status=status,
                    post_response=post_response,
                )

            if (current_success_count + current_error_count) == total_recipients_in_mailing:
                mailing.status = Mailing.COMPLETED
                mailing.save()
                logger.info(
                    f"Рассылка {mailing.pk} полностью завершена. Успешно: {current_success_count}, Ошибок: {current_error_count}"
                )
            elif current_success_count > 0 or current_error_count > 0:
                logger.warning(
                    f"Рассылка {mailing.pk} не завершена полностью. Успешно: {current_success_count}, Ошибок: {current_error_count}"
                )
                if mailing.status == Mailing.STARTED:
                    mailing.status = Mailing.PAUSED
                    mailing.save()

            logger.info(
                f"Завершена обработка рассылки {mailing.pk}. Успешно: {current_success_count}, Ошибок: {current_error_count}"
            )

    except Exception as e:
        logger.exception(f"Общая критическая ошибка в задаче send_mailing_emails_task: {e}")

    logger.info("Завершение задачи: send_mailing_emails_task")


def start():
    scheduler = BackgroundScheduler(timezone=settings.TIME_ZONE)

    scheduler.add_jobstore(DjangoJobStore(), "default")

    register_events(scheduler)

    register_job(
        scheduler,
        "interval",
        minutes=1,
        id="send_mailing_emails_job",
        max_instances=1,
        replace_existing=True,
        func=send_mailing_emails_task,
        misfire_grace_time=60,
    )

    logger.info("Запуск APScheduler...")
    scheduler.start()
