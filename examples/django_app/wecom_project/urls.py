from django.urls import path
from django.http import JsonResponse
from wecom_core.adapters.django_adapter import wecom_callback_view


def index(request):
    return JsonResponse({"message": "Django WeChat Callback Server is running!"})


def health(request):
    return JsonResponse({"status": "healthy", "service": "wecom-django"})


urlpatterns = [
    path('', index),
    path('health/', health),
    path('wechat/callback/', wecom_callback_view, name='wecom_callback'),
]
