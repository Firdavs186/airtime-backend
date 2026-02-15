from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from .models import Category, Product, ProductPopular, ProductSpec, FAQItem, SiteSettings


class ProductSpecInline(admin.TabularInline):
    model = ProductSpec
    extra = 0
    ordering = ('order', 'id')
    fields = ('name_ru', 'name_en', 'name_uz', 'value_ru', 'value_en', 'value_uz', 'order')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    actions = None
    list_display = ('name_ru', 'name_en', 'name_uz', 'product_count')
    list_filter = ()
    search_fields = ('name_en', 'name_ru', 'name_uz')
    ordering = ('order', 'id')
    list_per_page = 10

    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = _('Товаров')

    fieldsets = (
        (None, {
            'fields': ('name_en', 'name_ru', 'name_uz'),
        }),
    )


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    actions = None
    list_display = (
        'image_thumb',
        'name_ru',
        'category',
        'price_display',
        'display_currency',
    )
    list_display_links = ('name_ru',)
    list_editable = ('display_currency',)
    list_filter = ('category',)
    search_fields = ('name_en', 'name_ru', 'name_uz')
    ordering = ('order', 'id')
    list_per_page = 10
    autocomplete_fields = ('category',)
    inlines = (ProductSpecInline,)

    fieldsets = (
        (_('Категория'), {
            'fields': ('category',),
        }),
        (_('Название (3 языка)'), {
            'fields': ('name_en', 'name_ru', 'name_uz'),
        }),
        (_('Описание (3 языка)'), {
            'fields': ('description_en', 'description_ru', 'description_uz'),
            'classes': ('collapse',),
        }),
        (_('Цены'), {
            'description': _('Укажите цену в сумах и/или в долларах. На сайте отображается выбранная валюта.'),
            'fields': ('price_uzs', 'price_usd', 'display_currency'),
        }),
        (_('Фото товара'), {
            'description': _('Текущее фото (ниже). Чтобы добавить или заменить — загрузите новый файл. Чтобы удалить фото — отметьте «Очистить».'),
            'fields': ('image_preview', 'image'),
        }),
    )
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj and obj.pk and obj.image:
            return format_html(
                '<div style="margin-bottom:12px;">'
                '<img src="{}" width="200" height="200" style="object-fit:contain;border-radius:10px;border:1px solid #E6E3DD;" />'
                '</div>',
                obj.image.url,
            )
        return _('Фото пока нет. Загрузите файл ниже.')
    image_preview.short_description = _('Текущее фото')

    def image_thumb(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="48" height="48" style="object-fit: contain; border-radius: 6px;" />',
                obj.image.url,
            )
        return '—'
    image_thumb.short_description = _('Фото')

    def get_form(self, request, obj=None, **kwargs):
        form = super().get_form(request, obj, **kwargs)
        if form.base_fields.get('image'):
            form.base_fields['image'].help_text = _(
                'Загрузите файл для добавления или замены фото. Чтобы удалить — отметьте «Очистить».'
            )
        return form

    def price_display(self, obj):
        return obj.get_display_price()
    price_display.short_description = _('Цена')


@admin.register(ProductPopular)
class ProductPopularAdmin(admin.ModelAdmin):
    """Раздел «Популярные товары»: список всех товаров, выбор и порядок в блоке «Популярные»."""
    actions = None
    list_display = ('name_ru', 'category', 'is_popular', 'popular_order')
    list_display_links = ()
    list_editable = ('is_popular', 'popular_order')
    list_filter = ()
    search_fields = ('name_en', 'name_ru', 'name_uz')
    ordering = ('popular_order', 'id')
    list_per_page = 10
    autocomplete_fields = ('category',)

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('category')

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(FAQItem)
class FAQItemAdmin(admin.ModelAdmin):
    actions = None
    list_display = ('question_ru', 'question_en', 'order')
    list_editable = ('order',)
    ordering = ('order', 'id')
    list_per_page = 10
    fieldsets = (
        (_('Вопрос (3 языка)'), {
            'fields': ('question_ru', 'question_en', 'question_uz'),
        }),
        (_('Ответ (3 языка)'), {
            'fields': ('answer_ru', 'answer_en', 'answer_uz'),
        }),
        (None, {'fields': ('order',)}),
    )


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    actions = None
    list_per_page = 10
    list_display = ('address_short', 'phone', 'email', 'map_coords')
    fieldsets = (
        (_('Контактная информация'), {
            'fields': ('address', 'phone', 'email'),
        }),
        (_('Карта (Яндекс.Карты)'), {
            'description': _('Координаты для карты в футере и на странице контактов. Пример: 41.212793, 69.233596'),
            'fields': ('map_lat', 'map_lon'),
        }),
    )

    def address_short(self, obj):
        if not obj.address:
            return '—'
        return obj.address[:50] + '…' if len(obj.address) > 50 else obj.address
    address_short.short_description = _('Адрес')

    def map_coords(self, obj):
        if obj.map_lat is not None and obj.map_lon is not None:
            return f'{obj.map_lat}, {obj.map_lon}'
        return '—'
    map_coords.short_description = _('Координаты')

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False
