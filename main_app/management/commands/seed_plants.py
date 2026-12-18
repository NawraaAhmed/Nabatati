import json

from django.core.management.base import BaseCommand

from main_app.models import Plant


class Command(BaseCommand):
    help = 'Add the plants from main_app/data/plants.json to the database'

    def handle(self, *args, **options):
        # Read the list of plants from the JSON file
        with open('main_app/data/plants.json', encoding='utf-8') as file:
            plants = json.load(file)

        for plant in plants:
            # If a plant with this scientific name exists, update it.
            # Otherwise, create a new one.
            Plant.objects.update_or_create(
                scientific_name=plant['scientific_name'],
                defaults=plant,
            )
            print('Saved:', plant['common_name'])

        print('Done! Total plants:', Plant.objects.count())
