
import os
import django
import requests
import time
from dotenv import load_dotenv

load_dotenv()

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'project.settings')
django.setup()

from main_app.models import Plant

API_KEY = os.getenv('TREFLE_API_KEY')

BASE_URL = 'https://trefle.io/api/v1'

headers = {
    'Authorization': f'Bearer {API_KEY}'
}

# Plants to search for
searches = [
    # Indoor
    {'name': 'snake plant', 'category': 'Indoor'},
    {'name': 'pothos', 'category': 'Indoor'},
    {'name': 'monstera', 'category': 'Indoor'},
    {'name': 'peace lily', 'category': 'Indoor'},
    {'name': 'spider plant', 'category': 'Indoor'},

    # Flowers
    {'name': 'bougainvillea', 'category': 'Flowers'},
    {'name': 'hibiscus', 'category': 'Flowers'},
    {'name': 'jasmine', 'category': 'Flowers'},
    {'name': 'ixora', 'category': 'Flowers'},
    {'name': 'plumeria', 'category': 'Flowers'},
    {'name': 'desert rose', 'category': 'Flowers'},

    # Outdoor
    {'name': 'lantana', 'category': 'Outdoor'},
    {'name': 'oleander', 'category': 'Outdoor'},
    {'name': 'portulaca', 'category': 'Outdoor'},

    # Succulents
    {'name': 'aloe vera', 'category': 'Succulents'},
    {'name': 'jade plant', 'category': 'Succulents'},
    {'name': 'echeveria', 'category': 'Succulents'},
    {'name': 'kalanchoe', 'category': 'Succulents'},
    {'name': 'cactus', 'category': 'Succulents'},
]

imported_count = 0

# Search and import plants
for search in searches:

    plant_name = search['name']
    category = search['category']

    print('\nSearching for:', plant_name)

    try:
        response = requests.get(
            f'{BASE_URL}/plants/search',
            params={'q': plant_name},
            headers=headers,
            timeout=30
        )

        if response.status_code != 200:
            print('Search failed:', response.status_code)
            continue

        results = response.json().get('data', [])

    except requests.RequestException as error:
        print('Search error:', error)
        continue

    added = 0

    for item in results:

        if added == 2:
            break

        plant_id = item.get('id')
        common_name = item.get('common_name')

        if not plant_id or not common_name:
            continue

        # Avoid duplicate IDs
        if Plant.objects.filter(api_id=plant_id).exists():
            continue

        # Avoid duplicate names
        if Plant.objects.filter(
            common_name__iexact=common_name
        ).exists():
            continue

        # Get plant details
        details_url = item.get('links', {}).get('self')

        if not details_url:
            continue

        try:
            details_response = requests.get(
                f'https://trefle.io{details_url}',
                headers=headers,
                timeout=30
            )

            if details_response.status_code != 200:
                print('Details failed:', common_name)
                print('Status:', details_response.status_code)
                continue

            details = details_response.json().get('data', {})

        except requests.RequestException as error:
            print('Details error:', error)
            continue

        # Get plant information
        specifications = details.get('specifications') or {}
        growth = details.get('growth') or {}

        plant_type = (
            specifications.get('ligneous_type')
            or specifications.get('growth_habit')
            or ''
        )

        # Exclude trees
        if 'tree' in plant_type.lower():
            print('Skipped tree:', common_name)
            continue

        scientific_name = (
            details.get('scientific_name')
            or item.get('scientific_name')
            or ''
        )

        description = (
            growth.get('description')
            or details.get('observations')
            or ''
        )

        image = (
            details.get('image_url')
            or item.get('image_url')
            or ''
        )

        # Save plant in database
        Plant.objects.create(
            api_id=plant_id,
            common_name=common_name,
            scientific_name=scientific_name,
            description=description,
            image=image,
            watering='',
            sunlight='',
            care_level='',
            plant_type=plant_type,
            origin='',
            category=category
        )

        imported_count += 1
        added += 1

        print('Imported:', common_name, '-', category)

        time.sleep(0.5)

print('\nImport completed!')
print('Newly imported:', imported_count)
print('Total plants in database:', Plant.objects.count())