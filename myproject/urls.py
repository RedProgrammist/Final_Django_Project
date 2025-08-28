
from django.contrib import admin
from django.urls import path, include
from rest_framework import permissions
from rest_framework.routers import DefaultRouter
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

from main import views
from main.views import *

router = DefaultRouter()

router.register(r'haus', HausViewSet, basename='haus')
router.register(r'My_haus', MyHausViewSet, basename='my_haus')
router.register(r'reservation', ReservViewSet, basename='reservation')
router.register(r'login', LoginView, basename='login')
router.register(r'logout', LogoutView, basename='logout')
router.register(r'register', RegisterView, basename='register')
router.register(r'comment', CommentViewSet, basename='comment')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include(router.urls)),
]