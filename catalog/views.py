from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Category, Product, FAQItem, SiteSettings
from .serializers import (
    CategorySerializer,
    ProductSerializer,
    SiteSettingsSerializer,
    FAQItemSerializer,
)

from django.contrib.auth import authenticate, login, logout
from django.middleware.csrf import get_token
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated, AllowAny


class CategoryViewSet(viewsets.ModelViewSet):
    """Категории товаров. GET список, GET по id, POST, PUT, PATCH, DELETE."""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    filterset_fields = ['is_active']


class ProductViewSet(viewsets.ModelViewSet):
    """Товары. GET список, GET по id, POST, PUT, PATCH, DELETE."""
    queryset = Product.objects.select_related('category').prefetch_related('specs').all()
    serializer_class = ProductSerializer
    filterset_fields = ['category', 'is_active', 'is_popular', 'display_currency']

    @action(detail=False, methods=['get'], url_path=r'by-category/(?P<category_id>[^/.]+)')
    def by_category(self, request, category_id=None):
        """Список товаров по id категории. url_path — regex для DefaultRouter (re_path)."""
        qs = self.get_queryset().filter(category_id=category_id)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)


class FAQItemViewSet(viewsets.ModelViewSet):
    """FAQ: список вопросов-ответов. Поддерживает ?lang=ru|en|uz."""
    queryset = FAQItem.objects.all()
    serializer_class = FAQItemSerializer
    filterset_fields = []

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.setdefault('request', self.request)
        return context


class SiteSettingsViewSet(viewsets.ModelViewSet):
    """Настройки сайта (одна запись). GET, PUT, PATCH."""
    queryset = SiteSettings.objects.all()
    serializer_class = SiteSettingsSerializer
    http_method_names = ['get', 'put', 'patch', 'head', 'options']

    def get_object(self):
        return SiteSettings.load()

    def list(self, request, *args, **kwargs):
        obj = SiteSettings.load()
        serializer = self.get_serializer(obj)
        return Response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        obj = SiteSettings.load()
        serializer = self.get_serializer(obj)
        return Response(serializer.data)


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return Response({
                'detail': 'Successfully logged in',
                'user': {
                    'username': user.username,
                    'email': user.email,
                    'is_staff': user.is_staff,
                    'is_superuser': user.is_superuser
                },
                'csrf_token': get_token(request)
            })
        return Response({'detail': 'Invalid credentials'}, status=400)


class LogoutView(APIView):
    def post(self, request):
        logout(request)
        return Response({'detail': 'Successfully logged out'})


class UserView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        if not request.user.is_authenticated:
            return Response({
                'is_authenticated': False,
                'csrf_token': get_token(request)
            }, status=200)

        user = request.user
        return Response({
            'is_authenticated': True,
            'username': user.username,
            'email': user.email,
            'is_staff': user.is_staff,
            'is_superuser': user.is_superuser,
            'csrf_token': get_token(request)
        })
