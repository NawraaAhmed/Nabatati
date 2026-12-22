import calendar
from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render

from main_app.models import Plant, UserPlant, CareLog, PlantRequest
from main_app.forms import UserPlantForm, CareLogForm, PlantRequestForm


def home(request):
    if not request.user.is_authenticated:
        return render(request, 'home.html')

    if request.user.is_staff:
        return render(request, 'home.html', {
            'pending_requests_count': PlantRequest.objects.filter(status='Pending').count(),
        })

    user_plants = UserPlant.objects.filter(user=request.user)
    needs_water_count = 0
    for user_plant in user_plants:
        if user_plant.needs_water():
            needs_water_count += 1
    return render(request, 'home.html', {
        'plants_count': user_plants.count(),
        'needs_water_count': needs_water_count,
    })


def signup(request):
    if request.user.is_authenticated:
        return redirect('/')

    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('/')
    else:
        form = UserCreationForm()

    return render(request, 'registration/signup.html', {'form': form})


def plant_list(request):
    category = request.GET.get('category')
    search = request.GET.get('search', '').strip()
    plants = Plant.objects.all()
    if category:
        plants = plants.filter(category=category)
    if search:
        plants = plants.filter(
            Q(common_name__icontains=search) | Q(scientific_name__icontains=search)
        )
    return render(request, 'plants.html', {
        'plants': plants,
        'categories': Plant.CATEGORY_CHOICES,
        'selected_category': category,
        'search': search,
    })

def plant_detail(request, plant_id):
    plant = get_object_or_404(Plant, id=plant_id)
    return render(request, 'plant_detail.html', {'plant': plant})


@login_required
def add_user_plant(request, plant_id):
    if request.user.is_staff:
        return redirect('/admin/')
    plant = get_object_or_404(Plant, id=plant_id)
    if request.method == 'POST':
        form = UserPlantForm(request.POST)
        if form.is_valid():
            form.instance.user = request.user
            form.instance.plant = plant
            user_plant = form.save()
            messages.success(request, f'{user_plant.nickname or plant.common_name} was added to My Plants 🪴')
            return redirect('/my-plants/')
    else:
        form = UserPlantForm()
    if plant.watering:
        form.fields['water_every_days'].help_text = f'Recommended: {plant.watering}'
    return render(request, 'user_plant_form.html', {'form': form, 'plant': plant})


@login_required
def my_plants(request):
    if request.user.is_staff:
        return redirect('/admin/')
    search = request.GET.get('search', '').strip()
    user_plants = UserPlant.objects.filter(user=request.user)
    if search: # match the nickname or the plant's common or scientific name
        user_plants = user_plants.filter(
            Q(nickname__icontains=search)
            | Q(plant__common_name__icontains=search)
            | Q(plant__scientific_name__icontains=search)
        )
    return render(request, 'my_plants.html', {'user_plants': user_plants, 'search': search})


@login_required
def user_plant_detail(request, user_plant_id):
    if request.user.is_staff:
        return redirect('/admin/')
    user_plant = get_object_or_404(UserPlant, id=user_plant_id, user=request.user)

    today = date.today()
    try:
        year, month = map(int, request.GET.get('month', '').split('-'))
        first_day = date(year, month, 1)
    except ValueError:
        first_day = today.replace(day=1)
    prev_month = (first_day - timedelta(days=1)).replace(day=1)
    next_month = (first_day + timedelta(days=32)).replace(day=1)

    # only icon
    icons = {value: label.split()[0] for value, label in CareLog.ACTIVITY_CHOICES}

    icons_by_day = {}
    month_logs = user_plant.care_logs.filter(activity_date__year=first_day.year, activity_date__month=first_day.month)
    for care_log in month_logs:
        icons_by_day.setdefault(care_log.activity_date, []).append(icons[care_log.activity_type])

    weeks = []
    for week in calendar.Calendar(firstweekday=calendar.SUNDAY).monthdatescalendar(first_day.year, first_day.month):
        days = []
        for day in week:
            if day.month == first_day.month:
                days.append({'date': day, 'icons': icons_by_day.get(day, [])})
            else:
                days.append(None)
        weeks.append(days)

    return render(request, 'user_plant_detail.html', {
        'user_plant': user_plant,
        'activity_choices': CareLog.ACTIVITY_CHOICES,
        'weeks': weeks,
        'first_day': first_day,
        'prev_month': prev_month,
        'next_month': next_month,
        'today': today,
        # only the logs with notes are listed under the calendar
        'notes_logs': user_plant.care_logs.exclude(notes__isnull=True).exclude(notes=''),
    })

@login_required
def delete_user_plant(request, user_plant_id):
    if request.user.is_staff:
        return redirect('/admin/')
    user_plant = get_object_or_404(UserPlant, id=user_plant_id, user=request.user)
    if request.method == 'POST':
        user_plant.delete()
        messages.success(request, f'{user_plant.nickname or user_plant.plant.common_name} was deleted 🗑️')
        return redirect('/my-plants/')
    return render(request, 'confirm_delete.html', {'user_plant': user_plant})

@login_required
def edit_user_plant(request, user_plant_id):
    if request.user.is_staff:
        return redirect('/admin/')
    user_plant = get_object_or_404(UserPlant, id=user_plant_id, user=request.user)
    if request.method == 'POST':
        form = UserPlantForm(request.POST, instance=user_plant)
        if form.is_valid():
            form.save()
            messages.success(request, 'Plant updated ✏️')
            return redirect(f'/my-plants/{user_plant.id}/')
    else:
        form = UserPlantForm(instance=user_plant)
    if user_plant.plant.watering:
        form.fields['water_every_days'].help_text = f'Recommended: {user_plant.plant.watering}'
    return render(request, 'user_plant_form.html', {'form': form, 'plant': user_plant.plant, 'user_plant': user_plant})


@login_required
def add_care_log(request, user_plant_id):
    if request.user.is_staff:
        return redirect('/admin/')
    user_plant = get_object_or_404(UserPlant, id=user_plant_id, user=request.user)
    if request.method == 'POST':
        form = CareLogForm(request.POST)
        if form.is_valid():
            form.instance.user_plant = user_plant 
            care_log = form.save()
            messages.success(request, 'Care log added ✅')
            # back to the calendar month of the new log
            return redirect(f'/my-plants/{user_plant.id}/?month={care_log.activity_date:%Y-%m}')
    else:
        form = CareLogForm()
    return render(request, 'care_log_form.html', {'form': form, 'user_plant': user_plant})


@login_required
def toggle_care_log(request, user_plant_id):
    # a click on a calendar day: adds the chosen activity on that day, or removes it if it's already there
    if request.user.is_staff:
        return redirect('/admin/')
    user_plant = get_object_or_404(UserPlant, id=user_plant_id, user=request.user)
    if request.method != 'POST':
        return redirect(f'/my-plants/{user_plant.id}/')

    form = CareLogForm(request.POST)
    if not form.is_valid():
        return redirect(f'/my-plants/{user_plant.id}/')

    day = form.cleaned_data['activity_date']
    care_log = user_plant.care_logs.filter(
        activity_type=form.cleaned_data['activity_type'],
        activity_date=day,
    ).first()

    if care_log is None:
        form.instance.user_plant = user_plant
        form.save()
        messages.success(request, 'Care log added ✅')
    elif care_log.notes:
        # don't lose notes with one click
        messages.info(request, 'This log has notes, edit or delete it from the list below')
    else:
        care_log.delete()
        messages.success(request, 'Care log removed 🗑️')

    return redirect(f'/my-plants/{user_plant.id}/?month={day:%Y-%m}')


@login_required
def edit_care_log(request, care_log_id):
    if request.user.is_staff: # admins manage the app from /admin/
        return redirect('/admin/')
    care_log = get_object_or_404(CareLog, id=care_log_id, user_plant__user=request.user)
    if request.method == 'POST':
        form = CareLogForm(request.POST, instance=care_log)
        if form.is_valid():
            form.save()
            messages.success(request, 'Care log updated ✏️')
            return redirect(f'/my-plants/{care_log.user_plant.id}/')
    else:
        form = CareLogForm(instance=care_log)
    return render(request, 'care_log_form.html', {'form': form, 'user_plant': care_log.user_plant})


@login_required
def delete_care_log(request, care_log_id):
    if request.user.is_staff:
        return redirect('/admin/')
    care_log = get_object_or_404(CareLog, id=care_log_id, user_plant__user=request.user)
    if request.method == 'POST':
        care_log.delete()
        messages.success(request, 'Care log deleted 🗑️')
    return redirect(f'/my-plants/{care_log.user_plant.id}/')


@login_required
def plant_requests(request):
    if request.user.is_staff: 
        return redirect('/admin/')
    user_requests = PlantRequest.objects.filter(user=request.user)
    return render(request, 'plant_requests.html', {'plant_requests': user_requests})


@login_required
def add_plant_request(request):
    if request.user.is_staff:
        return redirect('/admin/')
    error = None
    if request.method == 'POST':
        form = PlantRequestForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data['common_name']
            if Plant.objects.filter(common_name__iexact=name).exists():
                error = 'This plant is already in our catalog 🌱'
            elif PlantRequest.objects.filter(user=request.user, common_name__iexact=name, status='Pending').exists():
                error = 'You already have a pending request for this plant.'
            else:
                form.instance.user = request.user
                form.save()
                messages.success(request, 'Request sent! An admin will review it soon 📝')
                return redirect('/plant-requests/')
    else:
        form = PlantRequestForm()
    return render(request, 'plant_request_form.html', {'form': form, 'error': error})


@login_required
def edit_plant_request(request, plant_request_id):
    if request.user.is_staff:
        return redirect('/admin/')
    # only pending requests can be changed
    plant_request = get_object_or_404(PlantRequest, id=plant_request_id, user=request.user, status='Pending')
    error = None
    if request.method == 'POST':
        form = PlantRequestForm(request.POST, instance=plant_request)
        if form.is_valid():
            name = form.cleaned_data['common_name']
            # exclude to prevent duplicate of itself
            other_requests = PlantRequest.objects.filter(user=request.user, common_name__iexact=name, status='Pending').exclude(id=plant_request.id)
            if Plant.objects.filter(common_name__iexact=name).exists():
                error = 'This plant is already in our catalog 🌱'
            elif other_requests.exists():
                error = 'You already have a pending request for this plant.'
            else:
                form.save()
                messages.success(request, 'Request updated ✏️')
                return redirect('/plant-requests/')
    else:
        form = PlantRequestForm(instance=plant_request)
    return render(request, 'plant_request_form.html', {'form': form, 'error': error})


@login_required
def delete_plant_request(request, plant_request_id):
    if request.user.is_staff:
        return redirect('/admin/')
    plant_request = get_object_or_404(PlantRequest, id=plant_request_id, user=request.user, status='Pending')
    if request.method == 'POST':
        plant_request.delete()
        messages.success(request, 'Request deleted 🗑️')
    return redirect('/plant-requests/')
