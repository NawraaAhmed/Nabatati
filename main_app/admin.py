from django.contrib import admin

from main_app.models import Plant, UserPlant, CareLog

# Register your models here.

class PlantAdmin(admin.ModelAdmin):
    list_display = ('common_name', 'scientific_name', 'care_level', 'plant_type')
    search_fields = ('common_name', 'scientific_name')
    list_filter = ('care_level', 'plant_type')


class UserPlantAdmin(admin.ModelAdmin):
    list_display = ('nickname', 'user', 'plant', 'health_status', 'date_added')
    search_fields = ('nickname', 'user__username', 'plant__common_name')
    list_filter = ('health_status', 'date_added')


class CareLogAdmin(admin.ModelAdmin):
    list_display = ('activity_type', 'user_plant', 'activity_date')
    list_filter = ('activity_type', 'activity_date')


admin.site.register(Plant, PlantAdmin)
admin.site.register(UserPlant, UserPlantAdmin)
admin.site.register(CareLog, CareLogAdmin)

