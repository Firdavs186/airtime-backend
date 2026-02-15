"""
Создаёт суперпользователя admin с паролем ynI8$5.
Запуск: python manage.py setup_admin
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

User = get_user_model()
USERNAME = 'admin'
PASSWORD = 'ynI8$5'


class Command(BaseCommand):
    help = 'Create or reset superuser admin with fixed password'

    def handle(self, *args, **options):
        user, created = User.objects.get_or_create(
            username=USERNAME,
            defaults={'is_staff': True, 'is_superuser': True},
        )
        user.set_password(PASSWORD)
        user.is_staff = True
        user.is_superuser = True
        user.save()
        if created:
            self.stdout.write(self.style.SUCCESS(f'Superuser "{USERNAME}" created.'))
        else:
            self.stdout.write(self.style.SUCCESS(f'Superuser "{USERNAME}" password updated.'))
