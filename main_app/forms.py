from .models import UserPlant
from django import forms

class UserPlantForm(forms.ModelForm):
    class Meta:
        model = UserPlant
        fields = ['nickname', 'location', 'health_status', 'notes']
