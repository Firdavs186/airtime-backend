#!/usr/bin/env python3
"""
Компилирует catalog/locale/*/LC_MESSAGES/django.po в .mo.
Нужен Babel: pip install Babel
Запуск из корня backend: python scripts/compile_mo.py
"""
from pathlib import Path

try:
    from babel.messages.pofile import read_po
    from babel.messages.mofile import write_mo
except ImportError:
    print('Установите Babel: pip install Babel')
    raise SystemExit(1)

base = Path(__file__).resolve().parent.parent / 'catalog' / 'locale'
for lang in ('ru', 'en', 'uz'):
    po_path = base / lang / 'LC_MESSAGES' / 'django.po'
    mo_path = base / lang / 'LC_MESSAGES' / 'django.mo'
    if not po_path.exists():
        print(f'Пропуск {lang}: нет файла {po_path}')
        continue
    with open(po_path, 'rb') as f:
        catalog = read_po(f, locale=lang)
    with open(mo_path, 'wb') as f:
        write_mo(f, catalog)
    print(f'Собрано: {mo_path}')
