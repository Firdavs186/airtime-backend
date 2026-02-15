"""
Кастомные обработчики ошибок: при 404/403 в админке — очистка токенов и редирект на логин.
Выход из админки без проверки CSRF (чтобы работал при запросах с фронта на :5173 через прокси).
"""
import json
from django.contrib.auth import logout
from django.http import HttpResponse
from django.shortcuts import redirect
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.views.defaults import page_not_found, permission_denied

ADMIN_PREFIX = '/admin'
ADMIN_LOGIN_PATH = '/admin/login/'


@csrf_exempt
@require_http_methods(['GET', 'POST'])
def admin_logout(request):
    """
    Выход из админки без проверки CSRF.
    Нужен, когда форма отправляется с localhost:5173 (прокси): CSRF-кука там не передаётся.
    Риск только в принудительном выходе пользователя — приемлемо.
    """
    logout(request)
    next_url = request.GET.get('next') or request.POST.get('next') or ADMIN_LOGIN_PATH
    if not next_url.startswith('/'):
        next_url = ADMIN_LOGIN_PATH
    return redirect(next_url)


def _admin_clear_and_redirect_html(title: str, message: str) -> str:
    """HTML-страница: очистка storage/cookies и редирект на /admin/login/."""
    # login_url подставится в urls.py через handler
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{title}</title></head>
<body>
<script>
(function() {{
  try {{ localStorage.clear(); sessionStorage.clear(); }} catch (e) {{}}
  var c = document.cookie.split(';');
  for (var i = 0; i < c.length; i++) {{
    var n = c[i].split('=')[0].trim();
    if (n) {{
      document.cookie = n + '=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/';
    }}
  }}
  window.location.replace(LOGIN_URL_JS);
}})();
</script>
<p>{message}</p>
</body></html>"""


def handler404(request, exception):
    """При 404 в /admin/ очищаем localStorage, cookies и редиректим на страницу входа."""
    if request.path.startswith(ADMIN_PREFIX):
        login_url = request.build_absolute_uri(ADMIN_LOGIN_PATH)
        html = _admin_clear_and_redirect_html(
            '404',
            'Страница не найдена. Перенаправление на страницу входа…',
        ).replace('LOGIN_URL_JS', json.dumps(login_url))
        return HttpResponse(html, status=404)
    return page_not_found(request, exception)


def handler403(request, exception):
    """При 403 в /admin/ очищаем localStorage, cookies и редиректим на страницу входа."""
    if request.path.startswith(ADMIN_PREFIX):
        login_url = request.build_absolute_uri(ADMIN_LOGIN_PATH)
        html = _admin_clear_and_redirect_html(
            '403',
            'Доступ запрещён. Перенаправление на страницу входа…',
        ).replace('LOGIN_URL_JS', json.dumps(login_url))
        return HttpResponse(html, status=403)
    return permission_denied(request, exception)
