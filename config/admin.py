"""
Кастомизация админки: только «Пользователи», без групп.
Регистрация админа: имя, логин, пароль. Без прав доступа и лишней персональной информации.
"""
from django import forms
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm
from django.contrib.auth.models import Group
from django.utils.translation import gettext_lazy as _

User = get_user_model()


class SimpleUserChangeForm(UserChangeForm):
    """Редактирование без поля пароля (без хэша и текста про хранение)."""
    class Meta(UserChangeForm.Meta):
        fields = ("username", "first_name")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if "password" in self.fields:
            del self.fields["password"]
        if "email" in self.fields:
            self.fields["email"].required = False


admin.site.unregister(Group)


class SimpleUserAddForm(AdminUserCreationForm):
    """Добавление пользователя: логин, имя, пароль (без чекбокса «использовать пароль»)."""
    first_name = forms.CharField(label=_("Имя"), max_length=150, required=False)

    class Meta(AdminUserCreationForm.Meta):
        fields = ("username", "first_name")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].required = True
        self.fields["password2"].required = True
        if "usable_password" in self.fields:
            del self.fields["usable_password"]
        if "email" in self.fields:
            self.fields["email"].required = False


class CustomUserAdmin(BaseUserAdmin):
    """Только имя, логин и пароль. Роль — всегда админ (is_staff, is_superuser)."""

    fieldsets = (
        (None, {"fields": ("username", "first_name")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("username", "first_name", "password1", "password2"),
            },
        ),
    )
    add_form = SimpleUserAddForm
    form = SimpleUserChangeForm
    actions = None
    list_display = ("username", "first_name")
    list_filter = ()
    list_per_page = 10
    search_fields = ("username", "first_name")
    ordering = ("username",)
    filter_horizontal = ()

    def has_add_permission(self, request):
        return request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def save_model(self, request, obj, form, change):
        if not change:
            obj.is_staff = True
            obj.is_superuser = True
        super().save_model(request, obj, form, change)


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


# В боковом меню один раздел «Пользователи» (без «Группы»).
# get_app_list вызывается с (request) или (request, app_label) — поддерживаем оба варианта.
_original_get_app_list = admin.site.get_app_list


def custom_get_app_list(request, app_label=None):
    if app_label is not None:
        app_list = _original_get_app_list(request, app_label)
    else:
        app_list = _original_get_app_list(request)
    out = []
    for app in app_list:
        if app["app_label"] == "auth":
            models = [m for m in app["models"] if m["object_name"] == "User"]
            if models:
                models[0]["name"] = "Пользователи"
                out.append({
                    "name": "Пользователи",
                    "app_label": app["app_label"],
                    "app_url": app["app_url"],
                    "has_module_perms": app["has_module_perms"],
                    "models": models,
                })
        else:
            out.append(app)
    return out


admin.site.get_app_list = custom_get_app_list
