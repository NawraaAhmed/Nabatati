<p align="center">
  <img src="main_app/static/images/logo.png" alt="Nabatati logo" width="250">
</p>

## About the Project

Nabatati (نباتاتي) means "my plants" in Arabic.

Nabatati is a web app that helps you take care of your plants.

You can find your plants in the plant list and add them to your own list. Then you can save every time you water, fertilize, prune or repot a plant, and the app shows you which plants need water.

If you can't find your plant in the list, you can ask the admin to add it.

![plants](screenshots/plants-page.png)
*Browse plants, search by name and filter by category.*

![calendar](screenshots/calendar.png)
*Care calendar: pick an activity and click a day to log it.*

## Technologies Used

- Python
- Django
- PostgreSQL
- HTML / CSS / JavaScript

## Features

- Sign up, log in and log out
- Browse all plants and search by name
- See plant details (watering, sunlight, care level, origin...)
- Add a plant to My Plants with a nickname and a location
- Edit and delete my plants
- Add, edit and delete care logs
- Set how often a plant needs water and see which plants need water now 💧
- Calendar view to mark care days
- Send a request for a new plant and follow its status (Pending / Approved / Rejected)
- The admin reviews the requests from the Django admin page

## Getting Started

### What you need

- Python
- PostgreSQL

### 1. Clone the repo

```bash
git clone https://github.com/NawraaAhmed/Nabatati.git
cd Nabatati
```

### 2. Install the packages

```bash
pip install -r requirements.txt
```

### 3. Make a `.env` file

Create a `.env` file in the root folder:

```env
DB_NAME=your-database-name
DB_PASSWORD=your-database-password
SECRET_KEY=your-secret-key
```

### 4. Make the database tables

```bash
python manage.py migrate
```

### 5. Add the plants

```bash
python manage.py seed_plants
```

### 6. (Optional) Make an admin account

```bash
python manage.py createsuperuser
```

### 7. Run the server

```bash
python manage.py runserver
```

Then open http://127.0.0.1:8000 in the browser.

## Database Models

### Plant

| Field             | Type   | Rules                                   |
| ----------------- | ------ | --------------------------------------- |
| `common_name`     | String | Required                                |
| `scientific_name` | String | Required, unique                        |
| `description`     | String | Optional                                |
| `image`           | Image  | Optional                                |
| `watering`        | String | Optional                                |
| `sunlight`        | String | Optional                                |
| `care_level`      | String | Easy / Medium / Hard                    |
| `origin`          | String | Optional                                |
| `category`        | String | Indoor / Outdoor / Flowers / Succulents |

### UserPlant

| Field              | Type   | Rules                            |
| ------------------ | ------ | -------------------------------- |
| `user`             | FK     | The owner                        |
| `plant`            | FK     | The plant from the list          |
| `nickname`         | String | Optional                         |
| `date_added`       | Date   | Added automatically              |
| `location`         | String | Living Room, Bedroom, Kitchen... |
| `health_status`    | String | Healthy / Needs Attention / Sick |
| `notes`            | String | Optional                         |
| `water_every_days` | Number | Optional                         |

### CareLog

| Field           | Type   | Rules                                        |
| --------------- | ------ | -------------------------------------------- |
| `user_plant`    | FK     | The plant this log belongs to                |
| `activity_type` | String | Watering / Fertilizing / Pruning / Repotting |
| `activity_date` | Date   | Today by default                             |
| `notes`         | String | Optional                                     |

### PlantRequest

| Field             | Type   | Rules                            |
| ----------------- | ------ | -------------------------------- |
| `user`            | FK     | Who sent the request             |
| `common_name`     | String | Required                         |
| `scientific_name` | String | Optional                         |
| `status`          | String | Pending / Approved / Rejected    |
| `admin_note`      | String | Optional, written by the admin   |
| `created_at`      | Date   | Added automatically              |
| `plant`           | FK     | The plant that was added, if any |

## Entity Relationships

![ERD](screenshots/NabatatiERD.drawio.png)

- One **User** has many **UserPlants**
- One **Plant** can be in many **UserPlants**
- One **UserPlant** has many **CareLogs**
- One **User** has many **PlantRequests**
- One **PlantRequest** can be linked to one **Plant**

## User Stories

- As a visitor, I want to browse and search plants without making an account.
- As a user, I want to sign up and log in so I can save my plants.
- As a user, I want to browse and search plants so I can find the ones I have.
- As a user, I want to add, view, edit and delete plants in My Plants.
- As a user, I want to add, edit and delete care logs for my plant so I remember what I did.
- As a user, I want to see which plants need water today so I don't forget them.
- As a user, I want to request a plant that is not in the list, and edit or delete my request while it is pending.
- As an admin, I want to add, edit and delete plants in the list.
- As an admin, I want to review plant requests and approve or reject them.

## Future Work

- Send a reminder when a plant needs water
- Let users upload a photo of their own plant
- Add more plants to the list

## References

- [Django Documentation](https://docs.djangoproject.com/)
- [SweetAlert2](https://sweetalert2.github.io/) - for the alert messages
- [Pillow](https://pillow.readthedocs.io/) - for the plant images
- [python-dotenv](https://pypi.org/project/python-dotenv/) - for the `.env` file
- [Google Fonts - Nunito](https://fonts.google.com/specimen/Nunito) - the font used in the app
- [MDN Web Docs](https://developer.mozilla.org/) - for HTML, CSS and JavaScript
