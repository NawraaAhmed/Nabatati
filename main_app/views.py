from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render

from main_app.models import Plant, UserPlant, CareLog
from main_app.forms import UserPlantForm, CareLogForm


def home(request):
    if not request.user.is_authenticated:
        return render(request, 'home.html')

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
    if category:
        plants = Plant.objects.filter(category=category)
    else:
        plants = Plant.objects.all()
    return render(request, 'plants.html', {
        'plants': plants,
        'categories': Plant.CATEGORY_CHOICES,
        'selected_category': category,
    })

def plant_detail(request, plant_id):
    plant = get_object_or_404(Plant, id=plant_id)
    return render(request, 'plant_detail.html', {'plant': plant})


@login_required
def add_user_plant(request, plant_id):
    plant = get_object_or_404(Plant, id=plant_id)
    if request.method == 'POST':
        form = UserPlantForm(request.POST)
        if form.is_valid():
            form.instance.user = request.user # the logged in user
            form.instance.plant = plant # the plant from the catalog
            form.save()
            return redirect('/my-plants/')
    else:
        form = UserPlantForm()
    return render(request, 'user_plant_form.html', {'form': form, 'plant': plant})


@login_required
def my_plants(request):
    user_plants = UserPlant.objects.filter(user=request.user)
    return render(request, 'my_plants.html', {'user_plants': user_plants})


@login_required
def user_plant_detail(request, user_plant_id):
    user_plant = get_object_or_404(UserPlant, id=user_plant_id, user=request.user)
    return render(request, 'user_plant_detail.html', {
        'user_plant': user_plant,
        'activity_choices': CareLog.ACTIVITY_CHOICES,
    })

@login_required
def delete_user_plant(request, user_plant_id):
    user_plant = get_object_or_404(UserPlant, id=user_plant_id, user=request.user)
    if request.method == 'POST':
        user_plant.delete()
        return redirect('/my-plants/')
    return render(request, 'confirm_delete.html', {'user_plant': user_plant})

@login_required
def edit_user_plant(request, user_plant_id):
    user_plant = get_object_or_404(UserPlant, id=user_plant_id, user=request.user)
    if request.method == 'POST':
        form = UserPlantForm(request.POST, instance=user_plant)
        if form.is_valid():
            form.save()
            return redirect(f'/my-plants/{user_plant.id}/')
    else:
        form = UserPlantForm(instance=user_plant)
    return render(request, 'user_plant_form.html', {'form': form, 'plant': user_plant.plant, 'user_plant': user_plant})


@login_required
def add_care_log(request, user_plant_id):
    user_plant = get_object_or_404(UserPlant, id=user_plant_id, user=request.user)
    if request.method == 'POST':
        form = CareLogForm(request.POST)
        if form.is_valid():
            form.instance.user_plant = user_plant # the plant this log belongs to
            form.save()
            return redirect(f'/my-plants/{user_plant.id}/')
    else:
        form = CareLogForm()
    return render(request, 'care_log_form.html', {'form': form, 'user_plant': user_plant})


@login_required
def edit_care_log(request, care_log_id):
    care_log = get_object_or_404(CareLog, id=care_log_id, user_plant__user=request.user)
    if request.method == 'POST':
        form = CareLogForm(request.POST, instance=care_log)
        if form.is_valid():
            form.save()
            return redirect(f'/my-plants/{care_log.user_plant.id}/')
    else:
        form = CareLogForm(instance=care_log)
    return render(request, 'care_log_form.html', {'form': form, 'user_plant': care_log.user_plant})


@login_required
def delete_care_log(request, care_log_id):
    care_log = get_object_or_404(CareLog, id=care_log_id, user_plant__user=request.user)
    if request.method == 'POST':
        care_log.delete()
    return redirect(f'/my-plants/{care_log.user_plant.id}/')
