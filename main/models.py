from random import choices

from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
import django_filters

HOUSE_TYPES = [
    ('APARTMENT', 'Apartment'),
    ('STUDIO', 'Studio'),
    ('PENTHOUSE', 'Penthouse'),
    ('HOUSE', 'House'),
    ('TOWNHOUSE', 'Townhouse'),
    ('COTTAGE', 'Cottage'),
    ('VILLA', 'Villa'),
    ('DUPLEX', 'Duplex'),
    ('ROOM', 'Room'),
    ('LOFT', 'Loft'),
    ('HOSTEL', 'Hostel'),
    ('GUESTHOUSE', 'Guesthouse'),
    ('DORM', 'Dormitory'),
    ('CABIN', 'Cabin'),
]
class Haus(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="houses")
    address = models.TextField()
    price = models.FloatField(validators=[MinValueValidator(0.0)])
    cnt_room = models.IntegerField(validators=[MinValueValidator(1)])
    haus_type = models.CharField(choices=HOUSE_TYPES)
    is_active = models.BooleanField(default=True)


class Reservation(models.Model):
    haus = models.ForeignKey(Haus, on_delete=models.CASCADE, related_name="reservations")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reservations")
    start_date = models.DateField()
    end_date = models.DateField()
    confirmed = models.BooleanField(default=False)

class Comment(models.Model):
    haus = models.ForeignKey(Haus, on_delete=models.CASCADE, related_name="comment")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="comment")
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    text = models.TextField()

class HausFilter(django_filters.FilterSet):
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr='gte', label="Min price")
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr='lte', label="Max price")
    min_rooms = django_filters.NumberFilter(field_name="cnt_room", lookup_expr='gte', label="Min rooms count")
    max_rooms = django_filters.NumberFilter(field_name="cnt_room", lookup_expr='lte', label="Max rooms count")
    haus_type = django_filters.ChoiceFilter(choices=HOUSE_TYPES, label="HausType")
    address = django_filters.CharFilter(field_name='address', lookup_expr='iexact',label="Address")

    order_by_rcnt = django_filters.OrderingFilter(fields=(('price', 'price'),),field_labels={'price': 'Price',},
                                             label="Price sort")
    order_by_pr = django_filters.OrderingFilter(fields=(('cnt_room', 'cnt_room'),),
                                             field_labels={'cnt_room': 'Rooms count',},label="Rooms sort")
    class Meta:
        model = Haus
        fields = ['haus_type']