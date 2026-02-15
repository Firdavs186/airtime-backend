from django.db import models
from django.utils.translation import gettext_lazy as _


class Category(models.Model):
    """Категория товаров. Название на 3 языках."""
    name_en = models.CharField(_('Название (EN)'), max_length=120)
    name_ru = models.CharField(_('Название (RU)'), max_length=120)
    name_uz = models.CharField(_('Название (UZ)'), max_length=120)
    order = models.PositiveIntegerField(_('Порядок'), default=0)
    is_active = models.BooleanField(_('Активна'), default=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = _('Категория')
        verbose_name_plural = _('Категории')

    def __str__(self):
        return self.name_ru or self.name_en


class Product(models.Model):
    """Товар: название и описание на 3 языках, цена в сумах и долларах."""
    CURRENCY_UZS = 'uzs'
    CURRENCY_USD = 'usd'
    CURRENCY_CHOICES = [
        (CURRENCY_UZS, _('Сум (UZS)')),
        (CURRENCY_USD, _('Доллар (USD)')),
    ]

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='products',
        verbose_name=_('Категория'),
    )
    name_en = models.CharField(_('Название (EN)'), max_length=255)
    name_ru = models.CharField(_('Название (RU)'), max_length=255)
    name_uz = models.CharField(_('Название (UZ)'), max_length=255)
    description_en = models.TextField(_('Описание (EN)'), blank=True)
    description_ru = models.TextField(_('Описание (RU)'), blank=True)
    description_uz = models.TextField(_('Описание (UZ)'), blank=True)
    price_uzs = models.DecimalField(
        _('Цена (сум)'),
        max_digits=14,
        decimal_places=0,
        null=True,
        blank=True,
        help_text=_('Цена в узбекских сумах'),
    )
    discount = models.PositiveIntegerField(
        _('Скидка (%)'),
        default=0,
        help_text=_('Процент скидки на товар (0-100)'),
    )
    price_usd = models.DecimalField(
        _('Цена (доллар)'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Цена в долларах США'),
    )
    display_currency = models.CharField(
        _('Показывать цену в'),
        max_length=6,
        choices=CURRENCY_CHOICES,
        default=CURRENCY_USD,
    )
    image = models.ImageField(
        _('Изображение'),
        upload_to='products/',
        blank=True,
        null=True,
    )
    order = models.PositiveIntegerField(_('Порядок'), default=0)
    is_active = models.BooleanField(_('Активен'), default=True)
    is_popular = models.BooleanField(
        _('Показывать в блоке «Популярные» на главной'),
        default=False,
        help_text=_('Если отмечено, товар попадёт в блок «Популярные товары» на главной странице.'),
    )
    popular_order = models.PositiveIntegerField(
        _('Порядок в блоке «Популярные»'),
        default=0,
        help_text=_('Чем меньше число, тем выше в списке.'),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = _('Товар')
        verbose_name_plural = _('Товары')

    def __str__(self):
        return self.name_ru or self.name_en

    def get_display_price(self):
        if self.display_currency == self.CURRENCY_UZS and self.price_uzs is not None:
            return f'{self.price_uzs:,.0f} сум'.replace(',', ' ')
        if self.display_currency == self.CURRENCY_USD and self.price_usd is not None:
            return f'${self.price_usd}'
        if self.price_usd is not None:
            return f'${self.price_usd}'
        if self.price_uzs is not None:
            return f'{self.price_uzs:,.0f} сум'.replace(',', ' ')
        return '—'


class ProductPopular(Product):
    """Прокси-модель для раздела «Популярные товары» в админке."""
    class Meta:
        proxy = True
        verbose_name = _('Популярный товар')
        verbose_name_plural = _('Популярные товары')


class ProductSpec(models.Model):
    """Характеристика товара: название и значение на 3 языках (например «Объём» — «100 мл»)."""
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='specs',
        verbose_name=_('Товар'),
    )
    name_ru = models.CharField(_('Название (RU)'), max_length=120)
    name_en = models.CharField(_('Название (EN)'), max_length=120)
    name_uz = models.CharField(_('Название (UZ)'), max_length=120)
    value_ru = models.CharField(_('Значение (RU)'), max_length=255, blank=True)
    value_en = models.CharField(_('Значение (EN)'), max_length=255, blank=True)
    value_uz = models.CharField(_('Значение (UZ)'), max_length=255, blank=True)
    order = models.PositiveIntegerField(_('Порядок'), default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = _('Характеристика товара')
        verbose_name_plural = _('Характеристики товара')

    def __str__(self):
        return f'{self.name_ru or self.name_en} — {self.product}'


class FAQItem(models.Model):
    """Вопрос-ответ для страницы FAQ. Тексты на 3 языках."""
    question_ru = models.CharField(_('Вопрос (RU)'), max_length=500)
    question_en = models.CharField(_('Вопрос (EN)'), max_length=500)
    question_uz = models.CharField(_('Вопрос (UZ)'), max_length=500)
    answer_ru = models.TextField(_('Ответ (RU)'), blank=True)
    answer_en = models.TextField(_('Ответ (EN)'), blank=True)
    answer_uz = models.TextField(_('Ответ (UZ)'), blank=True)
    order = models.PositiveIntegerField(_('Порядок'), default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = _('Вопрос FAQ')
        verbose_name_plural = _('FAQ')

    def __str__(self):
        return self.question_ru or self.question_en


class SiteSettings(models.Model):
    """
    Настройки сайта: адрес, телефон, координаты карты.
    Один объект (singleton).
    """
    address = models.CharField(
        _('Адрес'),
        max_length=400,
        blank=True,
        help_text=_('Отображается в футере и на странице контактов'),
    )
    phone = models.CharField(
        _('Телефон'),
        max_length=60,
        blank=True,
    )
    email = models.EmailField(_('Email'), blank=True)
    map_lat = models.DecimalField(
        _('Широта карты'),
        max_digits=10,
        decimal_places=6,
        null=True,
        blank=True,
        help_text=_('Например: 41.212793'),
    )
    map_lon = models.DecimalField(
        _('Долгота карты'),
        max_digits=10,
        decimal_places=6,
        null=True,
        blank=True,
        help_text=_('Например: 69.233596'),
    )

    class Meta:
        verbose_name = _('Настройки сайта')
        verbose_name_plural = _('Настройки сайта')

    def __str__(self):
        return 'Настройки сайта'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj
