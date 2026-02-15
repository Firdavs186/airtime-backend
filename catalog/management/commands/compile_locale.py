"""
Компилирует .po в .mo для языков админки (ru, en, uz).
Запуск: python manage.py compile_locale
"""
import os
from pathlib import Path

from django.core.management.base import BaseCommand

# Babel
try:
    from babel.messages.pofile import read_po
    from babel.messages.mofile import write_mo
    HAS_BABEL = True
except ImportError:
    HAS_BABEL = False


class Command(BaseCommand):
    help = 'Compile catalog locale .po files to .mo (ru, en, uz)'

    def handle(self, *args, **options):
        if not HAS_BABEL:
            self.stderr.write('Install Babel: pip install Babel')
            return
        base = Path(__file__).resolve().parent.parent.parent / 'locale'
        for lang in ('ru', 'en', 'uz'):
            po_path = base / lang / 'LC_MESSAGES' / 'django.po'
            mo_path = base / lang / 'LC_MESSAGES' / 'django.mo'
            if not po_path.exists():
                self.stdout.write(self.style.WARNING(f'Skip {lang}: {po_path} not found'))
                continue
            with open(po_path, 'rb') as f:
                catalog = read_po(f, locale=lang)
            with open(mo_path, 'wb') as f:
                write_mo(f, catalog)
            self.stdout.write(self.style.SUCCESS(f'Compiled {lang}: {mo_path}'))
