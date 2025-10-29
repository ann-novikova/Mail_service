import logging

from django.core.management import BaseCommand

from mail.services import send_mailing_emails

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Send current mailings"

    def handle(self, *args, **options):
        from mail.models import Mailing

        mailings_processed = 0
        success_count = 0
        errors_count = 0

        try:
            mailings = Mailing.objects.filter(
                status__in=[Mailing.CREATED, Mailing.STARTED],
            )

            if not mailings.exists():
                self.stdout.write(self.style.NOTICE("Нет активных рассылок для отправки."))
                return

            for mailing in mailings:
                mailings_processed += 1
                self.stdout.write(self.style.NOTICE(f"Обработка рассылки {mailing.pk}: {mailing.message.subject}"))

                try:
                    success, errors = send_mailing_emails(mailing.pk)
                    success_count += success
                    errors_count += errors

                except Exception as e:
                    logger.exception(f"Ошибка при отправке рассылки {mailing.pk}: {e}")
                    errors_count += mailing.recipients.count()
                    self.stdout.write(self.style.ERROR(f"Ошибка при отправке рассылки {mailing.pk}: {str(e)}"))
                    continue

            self.stdout.write(
                self.style.SUCCESS(f"Рассылки отправлены. Успешно: {success_count}, Ошибок: {errors_count}")
            )
        except Exception as e:
            logger.exception(f"Общая ошибка: {e}")
            self.stdout.write(self.style.ERROR(f"Общая ошибка: {str(e)}"))
