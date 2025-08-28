from rest_framework import serializers
from main.models import Haus, Reservation, Comment
from django.contrib.auth.models import User
from rest_framework.reverse import reverse

class Haus_ser_create(serializers.ModelSerializer):

    class Meta:
        model = Haus
        fields = ['title', 'description', 'address', 'price', 'cnt_room', 'haus_type']

class Haus_ser_show(serializers.HyperlinkedModelSerializer):
    haus_owner = serializers.SerializerMethodField()
    link = serializers.SerializerMethodField()
    class Meta:
        model = Haus
        fields = ['link', 'title', 'description', 'address', 'price', 'cnt_room', 'haus_type', 'haus_owner']

    def get_haus_owner(self, obj):
        return obj.owner.get_username()

    def get_link(self, obj):
        request = self.context.get("request")
        return reverse('haus-detail', args=[obj.pk], request=request)

class MyHaus_ser_show(serializers.HyperlinkedModelSerializer):
    haus_owner = serializers.SerializerMethodField()
    link = serializers.SerializerMethodField()
    class Meta:
        model = Haus
        fields = ['link', 'title', 'description', 'address', 'price', 'cnt_room', 'haus_type', 'haus_owner', 'is_active']

    def get_haus_owner(self, obj):
        return obj.owner.get_username()

    def get_link(self, obj):
        request = self.context.get("request")
        return reverse('my_haus-detail', args=[obj.pk], request=request)

class Haus_ser(serializers.ModelSerializer):

    class Meta:
        model = Haus
        fields = '__all__'


class Reserv_ser(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = '__all__'

class Reserv_ser_show(serializers.HyperlinkedModelSerializer):
    reserv_owner = serializers.SerializerMethodField()
    link = serializers.SerializerMethodField()
    haus_title = serializers.SerializerMethodField()
    class Meta:
        model = Reservation
        fields = ['link', 'reserv_owner', 'haus_title', 'start_date', 'end_date', 'confirmed']

    def get_reserv_owner(self, obj):
        return obj.user.get_username()
    def get_haus_title(self, obj):
        return obj.haus.title

    def get_link(self, obj):
        request = self.context.get("request")
        return reverse('reservation-detail', args=[obj.pk], request=request)

class Reserv_ser_create(serializers.ModelSerializer):

    class Meta:
        model = Reservation
        fields = ['haus', 'start_date', 'end_date']


class Comment_ser_show(serializers.HyperlinkedModelSerializer):
    link = serializers.SerializerMethodField()
    haus_title = serializers.SerializerMethodField()
    comment_autor = serializers.SerializerMethodField()
    class Meta:
        model = Comment
        fields = ['link', 'comment_autor', 'haus_title', 'rating', 'text']

    def get_comment_autor(self, obj):
        return obj.user.get_username()
    def get_haus_title(self, obj):
        return obj.haus.title

    def get_link(self, obj):
        request = self.context.get("request")
        return reverse('comment-detail', args=[obj.pk], request=request)

class Comment_ser_create(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['haus', 'rating', 'text']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = ['username', 'password', 'email']
        def create(self, validated_data):
            user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],
            email=validated_data.get('email', ''))
            return user

class LoginSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = ['email', 'password']


class Empty_ser(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = []
