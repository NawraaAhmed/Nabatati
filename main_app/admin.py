from django.contrib import admin

from main_app.models import Plant, UserPlant, CareLog

# Register your models here.

admin.site.register(Plant)
admin.site.register(UserPlant)
admin.site.register(CareLog)
