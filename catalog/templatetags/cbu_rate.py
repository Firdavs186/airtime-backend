"""
Курс доллара к суму (ЦБ РУз). Кэш 1 час.
"""
import json
import urllib.request

from django import template
from django.core.cache import cache

register = template.Library()

CACHE_KEY = 'cbu_usd_uzs_rate'
CACHE_TIMEOUT = 3600  # 1 час
CBU_USD_URL = 'https://cbu.uz/uz/arkhiv-kursov-valyut/json/USD/'


def get_usd_uzs_rate():
    """Возвращает курс 1 USD в сумах (строка) или None при ошибке."""
    rate = cache.get(CACHE_KEY)
    if rate is not None:
        return rate
    try:
        req = urllib.request.Request(
            CBU_USD_URL,
            headers={'User-Agent': 'Django-AirTime-Admin/1.0'},
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode())
        if data and isinstance(data, list) and len(data) > 0:
            rate = data[0].get('Rate')
            if rate is not None:
                rate = str(rate).strip()
                cache.set(CACHE_KEY, rate, CACHE_TIMEOUT)
                return rate
    except Exception:
        pass
    return None


@register.simple_tag
def cbu_usd_uzs():
    """Для шаблона: курс 1 USD в сумах (ЦБ РУз) или пустая строка."""
    return get_usd_uzs_rate() or ''
