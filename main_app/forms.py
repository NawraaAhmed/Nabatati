from .models import UserPlant, CareLog
from django import forms

class UserPlantForm(forms.ModelForm):
    class Meta:
        model = UserPlant
        fields = ['nickname', 'location', 'health_status', 'water_every_days', 'notes']


class CareLogForm(forms.ModelForm):
    class Meta:
        model = CareLog
        fields = ['activity_type', 'activity_date', 'notes']
        widgets = {
            'activity_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }
