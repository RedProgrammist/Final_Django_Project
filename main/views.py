from datetime import datetime

import django_filters
import rest_framework_simplejwt
from django.contrib.auth import authenticate
from django.contrib.auth.models import AnonymousUser
from django.db.models import Q
from django.shortcuts import render
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.generics import RetrieveUpdateDestroyAPIView, ListAPIView, DestroyAPIView, ListCreateAPIView
from rest_framework.mixins import *
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.renderers import JSONRenderer
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from rest_framework import mixins, viewsets
from rest_framework import filters
from main.models import Haus, HausFilter
from main.serializers import *
from datetime import datetime
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.permissions import AllowAny
from django.utils.deprecation import MiddlewareMixin
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework.decorators import api_view, action
from rest_framework.permissions import IsAuthenticated

class HausViewSet(viewsets.ModelViewSet):
    queryset = Haus.objects.all()
    serializer_class = Haus_ser_show
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_class = HausFilter

    def list(self, request, *args, **kwargs):
        qs = self.get_queryset()
        qs = qs.filter(is_active=True)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return Haus_ser_show
        return Haus_ser_create

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        instance = self.get_object()
        if instance.owner != self.request.user:
            raise PermissionDenied("You are not the owner")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.owner != self.request.user:
            raise PermissionDenied("You are not the owner")
        instance.delete()

class MyHausViewSet(viewsets.ModelViewSet):
    queryset = Haus.objects.all()
    serializer_class = MyHaus_ser_show
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_class = HausFilter


    def list(self, request, *args, **kwargs):
        qs = self.get_queryset()
        qs = qs.filter(owner=self.request.user)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    def perform_update(self, serializer):
        instance = self.get_object()
        if instance.owner != self.request.user:
            raise PermissionDenied("You are not the owner")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.owner != self.request.user:
            raise PermissionDenied("You are not the owner")
        instance.delete()
    @action(detail=True, methods=["get", "post"], url_path="set_active")
    def set_active(self, request, pk=None):
        haus = self.get_object()
        if haus.owner != request.user:
            return Response({"detail": "the house does not belong to you"}, status=status.HTTP_400_BAD_REQUEST)
        haus.is_active = True
        haus.save()
        return Response({"detail": f"{haus.title} is active"})
    @action(detail=True, methods=["get", "post"], url_path="set_not_active")
    def set_not_active(self, request, pk=None):
        haus = self.get_object()
        if haus.owner != request.user:
            return Response({"detail": "the house does not belong to you"}, status=status.HTTP_400_BAD_REQUEST)
        haus.is_active = False
        haus.save()
        return Response({"detail": f"{haus.title} is not active"})

class ReservViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.all()
    serializer_class = Reserv_ser_create
    permission_classes = [IsAuthenticated]
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return Reserv_ser_show
        return Reserv_ser_create

    def list(self, request, *args, **kwargs):
        qs = self.get_queryset()
        qs = qs.filter(Q(user=self.request.user) | Q(haus__owner=self.request.user))
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def perform_update(self, serializer):
        instance = self.get_object()
        if instance.user != self.request.user:
            raise PermissionDenied("You are not the owner")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.user != self.request.user:
            raise PermissionDenied("You are not the owner")
        instance.delete()


    @action(detail=True, methods=["get", "post"], url_path="cancel_reserve")
    def cancel_reserve(self, request, pk=None):
        reserv = self.get_object()
        if reserv.user != request.user and reserv.haus.owner != request.user:
            return Response({"detail": "Already reserved by another user and the house does not belong to you"}, status=status.HTTP_400_BAD_REQUEST)
        reserv.delete()
        return Response({"detail": f"reservation {reserv.id} delete by {request.user.username}"})

    @action(detail=True, methods=["get", "post"], url_path="reserve")
    def reserve_confirm(self, request, pk=None):
        reserv = self.get_object()
        if reserv.haus.owner != request.user:
            return Response({"detail": "the house does not belong to you"}, status=status.HTTP_400_BAD_REQUEST)
        reserv.confirmed = True
        reserv.save()
        return Response({"detail": f"reservation {reserv.id} confirmed by {request.user.username}"})

def check_reserv(haus, user):
    res = False
    for resv in Reservation.objects.all():
        res = res or (resv.haus == haus and resv.user == user)
    return res

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = Comment_ser_show
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return Comment_ser_show
        return Comment_ser_create

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
        if not check_reserv(self.request.user, serializer.validated_data.get('haus')):
            raise ValidationError("You have not reservation")

    def perform_update(self, serializer):
        instance = self.get_object()
        if instance.user != self.request.user:
            raise PermissionDenied("You are not the owner")
        serializer.save()

    def perform_destroy(self, instance):
        if instance.user != self.request.user:
            raise PermissionDenied("You are not the owner")
        instance.delete()


def login_with_email(email, password):
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return None
    if user.check_password(password) or user.password == password:
        return user
    return None

class LoginView(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]
    def list(self, request, *args, **kwargs):
        if isinstance(request.user, AnonymousUser):
            return Response({"detail": "You are not logged"})
        return Response({"detail": f"You are logged as {request.user.username}"})

    def create(self, request, *args, **kwargs):
        email = request.data.get('email')
        password = request.data.get('password')
        user = login_with_email(email, password)
        if user:
            refresh = RefreshToken.for_user(user)
            access_token = refresh.access_token
            access_expiry =datetime.utcfromtimestamp(access_token['exp'])
            refresh_expiry = datetime.utcfromtimestamp(refresh['exp'])
            response = Response("You are successful logged", status=status.HTTP_200_OK)
            response.set_cookie(
                key='access_token',
                value=str(access_token),
                httponly=True,
                secure=True,
                samesite='Lax',
                expires=access_expiry
            )
            response.set_cookie(
                key='refresh_token',
                value=str(refresh),
                httponly=True,
                secure=True,
                samesite='Lax',
                expires=refresh_expiry
            )
            return response
        else:
            return Response({"detail": "Invalid credentials"},
                        status=status.HTTP_401_UNAUTHORIZED)

class JWTAuthenticationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        access_token = request.COOKIES.get('access_token')
        refresh_token = request.COOKIES.get('refresh_token')
        if access_token:
            try:
                token = AccessToken(access_token)
                if datetime.utcfromtimestamp(token['exp']) < datetime.utcnow():
                    raise rest_framework_simplejwt.exceptions.TokenError('Token expired')
                request.META['HTTP_AUTHORIZATION'] = f'Bearer {access_token}'
            except rest_framework_simplejwt.exceptions.TokenError:
                new_access_token = self.refresh_access_token(refresh_token)
                if new_access_token:
                     request.META['HTTP_AUTHORIZATION'] = f'Bearer {new_access_token}'
                     request._new_access_token = new_access_token
                else:
                    self.clear_cookies(request)
        elif refresh_token:
            new_access_token = self.refresh_access_token(refresh_token)
            if new_access_token:
                request.META['HTTP_AUTHORIZATION'] = f'Bearer{new_access_token}'
                request._new_access_token = new_access_token
            else:
                self.clear_cookies(request)



    def refresh_access_token(self, refresh_token):
        try:
            refresh = RefreshToken(refresh_token)
            new_access_token = str(refresh.access_token)
            return new_access_token
        except TokenError:
            return None

    def process_response(self, request, response):
        new_access_token = getattr(request, '_new_access_token', None)
        if new_access_token:
            access_expiry = AccessToken(new_access_token)['exp']
            response.set_cookie(
            key='access_token',
            value=new_access_token,
            httponly=True,
            secure=False,
            samesite='Lax',
            expires=datetime.utcfromtimestamp(access_expiry)
            )
        return response

    def clear_cookies(self, request):
        request.COOKIES.pop('access_token', None)
        request.COOKIES.pop('refresh_token', None)

class LogoutView(viewsets.ModelViewSet):
    queryset = User.objects.none()
    serializer_class = Empty_ser
    def list(self, request, *args, **kwargs):
        if isinstance(request.user, AnonymousUser):
            return Response({"detail": "You are not logged"})
        return Response({"detail": f"You are logged as {request.user.username}"})

    def create(self, request):
        response = Response("You are logout", status=status.HTTP_204_NO_CONTENT)
        response.delete_cookie('access_token')
        response.delete_cookie('refresh_token')
        return response

def set_jwt_cookies(response, user):
    refresh_token = RefreshToken.for_user(user)
    access_token = refresh_token.access_token
    access_expiry = datetime.utcfromtimestamp(access_token['exp'])
    refresh_expiry = datetime.utcfromtimestamp(refresh_token['exp'])
    response.set_cookie(
        key='access_token',
        value=str(access_token),
        httponly=True,
        secure=False,
        samesite='Lax',
        expires=access_expiry)
    response.set_cookie(
        key='refresh_token',
        value=str(refresh_token),
        httponly=True,
        secure=False,
        samesite='Lax',
        expires=refresh_expiry)
class RegisterView(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def list(self, request, *args, **kwargs):
        if isinstance(request.user, AnonymousUser):
            return Response({"detail": "You are not logged"})
        return Response({"detail": f"You are logged as {request.user.username}"})

    def create(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            response = Response({'user': {'username': user.username,'email': user.email}}, status=status.HTTP_201_CREATED)
            set_jwt_cookies(response, user)
            return response
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




