from rest_framework import serializers
from .models import Category, Product, ProductSpec, FAQItem, SiteSettings


def get_request_lang(request):
    """Язык из ?lang= или Accept-Language. Допустимы: ru, en, uz."""
    if request and getattr(request, 'query_params', None):
        lang = (request.query_params.get('lang') or '').lower()
        if lang in ('ru', 'en', 'uz'):
            return lang
    if request and request.META.get('HTTP_ACCEPT_LANGUAGE'):
        # Берём первый подходящий
        for part in request.META['HTTP_ACCEPT_LANGUAGE'].split(','):
            code = part.split(';')[0].strip()[:2].lower()
            if code == 'ru':
                return 'ru'
            if code == 'uz':
                return 'uz'
            if code == 'en':
                return 'en'
    return 'en'


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name_en', 'name_ru', 'name_uz', 'order', 'is_active']


class ProductSpecSerializer(serializers.ModelSerializer):
    """Характеристика товара: name и value по языку запроса."""
    name = serializers.SerializerMethodField()
    value = serializers.SerializerMethodField()

    class Meta:
        model = ProductSpec
        fields = ['id', 'name', 'value', 'order']

    def _get_lang(self):
        request = self.context.get('request')
        return get_request_lang(request)

    def get_name(self, obj):
        lang = self._get_lang()
        return getattr(obj, f'name_{lang}', '') or obj.name_en

    def get_value(self, obj):
        lang = self._get_lang()
        return getattr(obj, f'value_{lang}', '') or obj.value_en


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name_ru', read_only=True)
    price_display = serializers.CharField(source='get_display_price', read_only=True)
    specs = ProductSpecSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'category', 'category_name',
            'name_en', 'name_ru', 'name_uz',
            'description_en', 'description_ru', 'description_uz',
            'price_uzs', 'price_usd', 'display_currency', 'price_display',
            'discount',
            'image', 'order', 'is_active',
            'is_popular', 'popular_order',
            'specs',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']


class SiteSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSettings
        fields = ['id', 'address', 'phone', 'email', 'map_lat', 'map_lon']


class FAQItemSerializer(serializers.ModelSerializer):
    """Сериализатор FAQ с полями question/answer по языку запроса."""
    question = serializers.SerializerMethodField()
    answer = serializers.SerializerMethodField()

    class Meta:
        model = FAQItem
        fields = ['id', 'question', 'answer', 'order']

    def get_question(self, obj):
        request = self.context.get('request')
        lang = get_request_lang(request)
        return getattr(obj, f'question_{lang}', '') or obj.question_en

    def get_answer(self, obj):
        request = self.context.get('request')
        lang = get_request_lang(request)
        return getattr(obj, f'answer_{lang}', '') or obj.answer_en
