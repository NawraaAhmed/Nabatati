from django.contrib import admin

from main_app.models import Plant, UserPlant, CareLog, PlantRequest

# Register your models here.

class PlantAdmin(admin.ModelAdmin):
    list_display = ('common_name', 'scientific_name', 'category', 'care_level')
    search_fields = ('common_name', 'scientific_name')
    list_filter = ('category', 'care_level')


class UserPlantAdmin(admin.ModelAdmin):
    list_display = ('nickname', 'user', 'plant', 'health_status', 'date_added')
    search_fields = ('nickname', 'user__username', 'plant__common_name')
    list_filter = ('health_status', 'date_added')


class CareLogAdmin(admin.ModelAdmin):
    list_display = ('activity_type', 'user_plant', 'activity_date')
    list_filter = ('activity_type', 'activity_date')


class PlantRequestAdmin(admin.ModelAdmin):
    list_display = ('common_name', 'scientific_name', 'user', 'status', 'created_at')
    list_editable = ('status',)
    # the request belongs to the user: the admin only reviews it
    readonly_fields = ('user', 'common_name', 'scientific_name', 'created_at')
    search_fields = ('common_name', 'scientific_name', 'user__username')
    list_filter = ('status', 'created_at')

    # requests come from users, so the admin can't add one
    def has_add_permission(self, request):
        return False


admin.site.register(Plant, PlantAdmin)
admin.site.register(UserPlant, UserPlantAdmin)
admin.site.register(CareLog, CareLogAdmin)
admin.site.register(PlantRequest, PlantRequestAdmin)
