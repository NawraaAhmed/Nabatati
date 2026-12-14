from django.db import models
from django.contrib.auth import get_user_model

# Create your models here.

class Plant(models.Model):
    common_name = models.CharField(max_length=100)
    scientific_name = models.CharField(max_length=100, null=True)
    description = models.TextField(null=True)
    image = models.URLField(null=True)
    watering = models.CharField(max_length=100, null=True)
    sunlight = models.CharField(max_length=100, null=True)
    care_level = models.CharField(max_length=50, null=True)
    plant_type = models.CharField(max_length=50, null=True)
    origin = models.CharField(max_length=100, null=True)
    api_id = models.IntegerField(null=True, unique=True)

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

    nickname = models.CharField(max_length=100, null=True)
    date_added = models.DateField(auto_now_add=True)
    location = models.CharField(max_length=100, null=True)
    health_status = models.CharField(
        max_length=30,
        choices=HEALTH_CHOICES,
        default='Healthy'
    )
    notes = models.TextField(null=True)

    def __str__(self):
        return f"{self.nickname} - {self.user.username}"

    class Meta:
        db_table = 'user_plant'
        ordering = ['-date_added']


class CareLog(models.Model):

    ACTIVITY_CHOICES = [
        ('Watering', 'Watering'),
        ('Fertilizing', 'Fertilizing'),
        ('Pruning', 'Pruning'),
        ('Repotting', 'Repotting')
    ]

    activity_type = models.CharField(max_length=30, choices=ACTIVITY_CHOICES)
    activity_date = models.DateField()
    notes = models.TextField(null=True)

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
