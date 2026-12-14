
import os
import django
import requests
from dotenv import load_dotenv

load_dotenv()

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')
django.setup()

from main_app.models import Plant

API_KEY = os.getenv('PERENUAL_API_KEY')

url = 'https://www.perenual.com/api/v2/species-list'

params = {
    'key': API_KEY,
    'page': 1
}

response = requests.get(url, params=params)
data = response.json()

plants = data.get('data', [])[:20]

for item in plants:

    plant_id = item.get('id')

    details_url = f'https://www.perenual.com/api/v2/species/details/{plant_id}'

    details_response = requests.get(
        details_url,
        params={'key': API_KEY}
    )

    if details_response.status_code != 200:
        print('Could not import:', item.get('common_name'))
        continue

    details = details_response.json()

    scientific_name = details.get('scientific_name') or []
    sunlight = details.get('sunlight') or []
    origin = details.get('origin') or []

    image_data = details.get('default_image') or {}

    Plant.objects.update_or_create(
        api_id=plant_id,
        defaults={
            'common_name': details.get('common_name') or 'Unknown',
            'scientific_name': ', '.join(scientific_name),
            'description': details.get('description') or '',
            'image': image_data.get('original_url') or '',
            'watering': details.get('watering') or '',
            'sunlight': ', '.join(sunlight),
            'care_level': details.get('care_level') or '',
            'plant_type': details.get('type') or '',
            'origin': ', '.join(origin)
        }
    )

    print('Imported:', details.get('common_name'))

print('Import completed!')
print('Total plants in database:', Plant.objects.count())