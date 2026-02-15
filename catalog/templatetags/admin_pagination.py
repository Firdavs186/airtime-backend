"""Тег для ссылок пагинации в админке (предыдущая / следующая страница)."""
from django.contrib.admin.views.main import PAGE_VAR
from django import template

register = template.Library()


@register.simple_tag
def changelist_page_query(cl, page_num):
    """Возвращает query string для страницы списка (для использования в ?...)."""
    return cl.get_query_string({PAGE_VAR: page_num})
