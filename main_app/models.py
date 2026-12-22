from datetime import date
from django.db import models
from django.contrib.auth import get_user_model

# Create your models here.

class Plant(models.Model):

    CATEGORY_CHOICES = [
        ('Indoor', 'Indoor'),
        ('Outdoor', 'Outdoor'),
        ('Flowers', 'Flowers'),
        ('Succulents', 'Succulents')
    ]

    CARE_LEVEL_CHOICES = [
        ('Easy', 'Easy'),
        ('Medium', 'Medium'),
        ('Hard', 'Hard')
    ]

    common_name = models.CharField(max_length=100)
    scientific_name = models.CharField(max_length=150, unique=True)
    description = models.TextField(null=True, blank=True)
    image = models.ImageField(upload_to='plants/', null=True, blank=True)
    watering = models.CharField(max_length=100, null=True, blank=True)
    sunlight = models.TextField(null=True, blank=True)
    care_level = models.CharField(max_length=30, choices=CARE_LEVEL_CHOICES, null=True, blank=True)
    origin = models.TextField(null=True, blank=True)
    category = models.CharField(max_length=30, choices=CATEGORY_CHOICES)

    def __str__(self):
        return self.common_name

    class Meta:
        db_table = 'plant'
        ordering = ['common_name']


class UserPlant(models.Model):

    HEALTH_CHOICES = [
        ('Healthy', 'Healthy'),
        ('Needs Attention', 'Needs Attention'),
        ('Sick', 'Sick')
    ]

    LOCATION_CHOICES = [
        ('Living Room', 'Living Room'),
        ('Bedroom', 'Bedroom'),
        ('Kitchen', 'Kitchen'),
        ('Bathroom', 'Bathroom'),
        ('Office', 'Office'),
        ('Balcony', 'Balcony'),
        ('Garden', 'Garden'),
        ('Other', 'Other')
    ]

    user = models.ForeignKey(
        get_user_model(),
        on_delete=models.CASCADE,
        related_name='my_plants'
    )

    plant = models.ForeignKey(
        Plant,
        on_delete=models.PROTECT,
        related_name='user_plants'
    )

    nickname = models.CharField(max_length=100, null=True, blank=True)
    date_added = models.DateField(auto_now_add=True)
    location = models.CharField(max_length=100, choices=LOCATION_CHOICES, null=True, blank=True)
    health_status = models.CharField(
        max_length=30,
        choices=HEALTH_CHOICES,
        default='Healthy'
    )
    notes = models.TextField(null=True, blank=True)
    water_every_days = models.PositiveIntegerField('Water every (days)', null=True, blank=True)

    def __str__(self):
        if self.nickname:
            return f"{self.nickname} - {self.user.username}"
        return f"{self.plant.common_name} - {self.user.username}"

    def days_since_watered(self):
        last_watering = self.care_logs.filter(activity_type='Watering').first()
        if last_watering:
            return (date.today() - last_watering.activity_date).days
        return None

    def days_until_watering(self):
        if not self.water_every_days:
            return None
        days = self.days_since_watered()
        if days is None:
            return 0 # never watered, so it needs water now
        return self.water_every_days - days

    def needs_water(self):
        days_left = self.days_until_watering()
        return days_left is not None and days_left <= 0

    class Meta:
        db_table = 'user_plant'
        ordering = ['-date_added']


class CareLog(models.Model):

    ACTIVITY_CHOICES = [
        ('Watering', '💧 Watering'),
        ('Fertilizing', '🌱 Fertilizing'),
        ('Pruning', '✂️ Pruning'),
        ('Repotting', '🪴 Repotting')
    ]

    activity_type = models.CharField(max_length=30, choices=ACTIVITY_CHOICES)
    activity_date = models.DateField(default=date.today)
    notes = models.TextField(null=True, blank=True)

    user_plant = models.ForeignKey(
        UserPlant,
        on_delete=models.CASCADE,
        related_name='care_logs'
    )

    def __str__(self):
        return f"{self.activity_type} - {self.user_plant}"

    class Meta:
        db_table = 'care_log'
        ordering = ['-activity_date']


class PlantRequest(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending ⏳'),
        ('Approved', 'Approved ✅'),
        ('Rejected', 'Rejected ❌')
    ]

    user = models.ForeignKey(
        get_user_model(),
        on_delete=models.CASCADE,
        related_name='plant_requests'
    )

    common_name = models.CharField(max_length=100)
    scientific_name = models.CharField(max_length=150, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    admin_note = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    plant = models.ForeignKey(
        Plant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='requests'
    )

    def __str__(self):
        return f"{self.common_name} - {self.user.username}"

    class Meta:
        db_table = 'plant_request'
        ordering = ['-created_at']
