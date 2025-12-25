from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.db import models
from django.db.models import Count, F, Q
from django.db.models.functions import TruncMonth
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from decimal import Decimal

# Assuming these models exist as per previous context
from .models import AdminUser, DriverProfile, Truck, Load, Task, Client
from .forms import TruckForm, AdminUserUpdateForm, AdminPasswordChangeForm, AdminUserCreationForm, SuperuserCreationForm, LoadForm


def is_superuser(user):
    return user.is_authenticated and user.is_superuser


# Helper function to get common dashboard context
def get_common_dashboard_context(request):
    admin_users = AdminUser.objects.all()
    driver_profiles = DriverProfile.objects.all()

    # Get all trucks for filtering and map data
    truck_list_all = Truck.objects.select_related('driver_profile').all().order_by('license_plate')

    total_trucks = truck_list_all.count()
    available_trucks = DriverProfile.objects.filter(status='AVAILABLE').count()
    total_revenue = Task.objects.filter(status='COMPLETED').aggregate(total_revenue=models.Sum('load__price'))['total_revenue'] or Decimal('0.00')
    total_expenses = total_revenue * Decimal('0.20') # Example expense rate
    net_profit = total_revenue - total_expenses
    completed_loads_count = Task.objects.filter(status='COMPLETED').count()
    blocked_driver_profiles = DriverProfile.objects.filter(is_blocked=True).count()

    # Data for charts (from original index.html)
    shipments_data = Task.objects.filter(
        date__gte=timezone.now().date() - timezone.timedelta(days=7)
    ).values('date').annotate(count=Count('id')).order_by('date')
    shipments_chart_data = {
        'labels': [data['date'].strftime('%b %d') for data in shipments_data],
        'data': [data['count'] for data in shipments_data]
    }

    truck_status_data = DriverProfile.objects.values('status').annotate(count=Count('id'))
    truck_status_chart_data = {
        'labels': [item['status'] for item in truck_status_data],
        'data': [item['count'] for item in truck_status_data]
    }

    monthly_revenue = Task.objects.filter(status='COMPLETED').annotate(
        month=TruncMonth('date')
    ).values('month').annotate(
        total_monthly_revenue=models.Sum('load__price')
    ).order_by('month')
    monthly_revenue_data = {
        'labels': [data['month'].strftime('%Y-%m') for data in monthly_revenue],
        'data': [float(data['total_monthly_revenue']) for data in monthly_revenue]
    }

    # Admin user profile info for topbar
    admin_user_full_name = request.user.full_name if request.user.full_name else request.user.username
    admin_user_email = request.user.email
    admin_user_profile_picture_url = request.user.profile_picture.url if request.user.profile_picture and request.user.profile_picture.name else None

    context = {
        'admin_users': admin_users,
        'driver_profiles': driver_profiles,
        'total_trucks': total_trucks,
        'available_trucks': available_trucks,
        'total_revenue': total_revenue,
        'total_expenses': total_expenses,
        'net_profit': net_profit,
        'completed_loads_count': completed_loads_count,
        'blocked_driver_profiles': blocked_driver_profiles,
        'shipments_chart_data': shipments_chart_data,
        'truck_status_chart_data': truck_status_chart_data,
        'monthly_revenue_data': monthly_revenue_data,
        'admin_user_full_name': admin_user_full_name,
        'admin_user_email': admin_user_email,
        'admin_user_profile_picture_url': admin_user_profile_picture_url,
    }
    return context


@login_required
@user_passes_test(is_superuser)
def dashboard(request):
    context = get_common_dashboard_context(request)
    context['recent_tasks'] = Task.objects.select_related('truck__driver_profile', 'load').order_by('-date')[:5]
    context['top_driver_profiles'] = DriverProfile.objects.annotate(task_count=Count('trucks__task')).order_by('?')[:3]

    return render(request, 'dashboard/dashboard_content.html', context)


@login_required
@user_passes_test(is_superuser)
def trucks_list(request):
    context = get_common_dashboard_context(request) # Get common context

    truck_list = Truck.objects.select_related('driver_profile').all().order_by('license_plate')

    search_query = request.GET.get('search', '')
    type_filter = request.GET.get('type', 'all')
    status_filter = request.GET.get('status', 'all')

    if search_query:
        truck_list = truck_list.filter(
            Q(driver_profile__full_name__icontains=search_query) | 
            Q(license_plate__icontains=search_query)
        )
    if type_filter != 'all':
        truck_list = truck_list.filter(vehicle_type=type_filter)
    if status_filter != 'all':
        if status_filter == 'Bloklangan':
            truck_list = truck_list.filter(driver_profile__is_blocked=True)
        else:
            status_map = {
                "Bo'sh": 'AVAILABLE',
                "Yo'lda": 'ON_LOAD',
            }
            truck_list = truck_list.filter(driver_profile__status=status_map.get(status_filter))

    paginator = Paginator(truck_list, 10)
    page_number = request.GET.get('page')
    trucks = paginator.get_page(page_number)

    context.update({
        'trucks': trucks,
        'filters': {
            'search': search_query,
            'type': type_filter,
            'status': status_filter,
        }
    })
    return render(request, 'dashboard/trucks_content.html', context)


@login_required
@user_passes_test(is_superuser)
def add_truck(request):
    context = get_common_dashboard_context(request)
    if request.method == 'POST':
        form = TruckForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Yuk mashinasi muvaffaqiyatli qo\'shildi!')
            return redirect('trucks_list')
        else:
            messages.error(request, 'Yuk mashinasini qo\'shishda xato yuz berdi.')
    else:
        form = TruckForm()
    context['form'] = form
    return render(request, 'add_truck.html', context)


@login_required
@user_passes_test(is_superuser)
def edit_truck(request, truck_id):
    truck = get_object_or_404(Truck, id=truck_id)
    context = get_common_dashboard_context(request)
    if request.method == 'POST':
        form = TruckForm(request.POST, instance=truck)
        if form.is_valid():
            form.save()
            messages.success(request, 'Yuk mashinasi muvaffaqiyatli tahrirlandi!')
            return redirect('trucks_list')
        else:
            messages.error(request, 'Yuk mashinasini tahrirlashda xato yuz berdi.')
    else:
        form = TruckForm(instance=truck)
    context['form'] = form
    return render(request, 'edit_truck.html', context)


@login_required
@user_passes_test(is_superuser)
def block_driver(request, driver_id):
    driver = get_object_or_404(DriverProfile, id=driver_id)
    driver.is_blocked = True
    driver.save()
    messages.success(request, f'{driver.full_name} bloklandi.')
    return redirect('trucks_list')


@login_required
@user_passes_test(is_superuser)
def unblock_driver(request, driver_id):
    driver = get_object_or_404(DriverProfile, id=driver_id)
    driver.is_blocked = False
    driver.save()
    messages.success(request, f'{driver.full_name} blokdan chiqarildi.')
    return redirect('trucks_list')


@login_required
@user_passes_test(is_superuser)
def map_view(request):
    context = get_common_dashboard_context(request)
    truck_list_all = Truck.objects.select_related('driver_profile').all()
    trucks_for_map = list(truck_list_all.values('id', 'license_plate', 'latitude', 'longitude', 'vehicle_type', 'driver_profile__full_name', 'driver_profile__status'))
    context['trucks_for_map'] = trucks_for_map
    return render(request, 'dashboard/map_content.html', context)


@login_required
@user_passes_test(is_superuser)
def shippers_list(request):
    context = get_common_dashboard_context(request)
    
    if request.method == 'POST':
        load_form = LoadForm(request.POST)
        if 'create_load' in request.POST:
            if load_form.is_valid():
                load_form.save()
                messages.success(request, 'Yuk muvaffaqiyatli qo\'shildi!')
                return redirect('shippers_list')
            else:
                for field, errors in load_form.errors.items():
                    for error in errors:
                        messages.error(request, f"Yuk qo'shishda xato - {field}: {error}")
                messages.error(request, 'Yuk qo\'shishda xato yuz berdi. Iltimos, barcha maydonlarni to\'g\'ri to\'ldiring.')
    else:
        load_form = LoadForm()

    context['clients'] = Client.objects.all()
    context['trucks'] = Truck.objects.all() # Needed for assignment form
    context['load_form'] = load_form
    return render(request, 'dashboard/shippers_content.html', context)


@login_required
@user_passes_test(is_superuser)
def reports_view(request):
    context = get_common_dashboard_context(request)
    
    # Existing reports data
    context['tasks'] = Task.objects.select_related('truck__driver_profile', 'client', 'load').annotate(
        expense=F('load__price') * Decimal('0.20'),
        profit=F('load__price') * Decimal('0.80')
    ).order_by('-date')

    # Filtering for reports
    start_date_str = request.GET.get('start_date')
    end_date_str = request.GET.get('end_date')

    if start_date_str:
        start_date = timezone.datetime.strptime(start_date_str, '%Y-%m-%d').date()
        context['tasks'] = context['tasks'].filter(date__gte=start_date)
    if end_date_str:
        end_date = timezone.datetime.strptime(end_date_str, '%Y-%m-%d').date()
        context['tasks'] = context['tasks'].filter(date__lte=end_date)

    # Recalculate summary stats based on filtered tasks
    filtered_tasks = context['tasks']
    context['total_revenue'] = filtered_tasks.filter(status='COMPLETED').aggregate(total_revenue=models.Sum('load__price'))['total_revenue'] or Decimal('0.00')
    context['total_expenses'] = context['total_revenue'] * Decimal('0.20')
    context['net_profit'] = context['total_revenue'] - context['total_expenses']
    context['completed_loads_count'] = filtered_tasks.filter(status='COMPLETED').count()

    return render(request, 'dashboard/reports_content.html', context)


@login_required
@user_passes_test(is_superuser)
def settings_view(request):
    context = get_common_dashboard_context(request)
    if request.method == 'POST':
        profile_form = AdminUserUpdateForm(request.POST, request.FILES, instance=request.user)
        password_form = AdminPasswordChangeForm(user=request.user, data=request.POST)
        admin_user_form = AdminUserCreationForm(request.POST)
        superuser_form = SuperuserCreationForm(request.POST)

        if 'profile_update' in request.POST:
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Profil muvaffaqiyatli yangilandi!')
            else:
                for field, errors in profile_form.errors.items():
                    for error in errors:
                        messages.error(request, f"Profilni yangilashda xato - {field}: {error}")
                messages.error(request, 'Profilni yangilashda xato yuz berdi.')
        
        elif 'password_change' in request.POST:
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Parol muvaffaqiyatli o\'zgartirildi!')
            else:
                for field, errors in password_form.errors.items():
                    for error in errors:
                        messages.error(request, f"Parolni o'zgartirishda xato - {field}: {error}")
                messages.error(request, 'Parolni o\'zgartirishda xato yuz berdi.')
        
        elif 'create_user' in request.POST:
            if admin_user_form.is_valid():
                user = admin_user_form.save()
                messages.success(request, f'Foydalanuvchi "{user.username}" muvaffaqiyatli yaratildi!')
            else:
                for field, errors in admin_user_form.errors.items():
                    for error in errors:
                        messages.error(request, f"Foydalanuvchi yaratishda xato - {field}: {error}")
                messages.error(request, 'Foydalanuvchi yaratishda xato yuz berdi.')

        elif 'create_superuser' in request.POST:
            if superuser_form.is_valid():
                superuser = superuser_form.save()
                messages.success(request, f'Superfoydalanuvchi "{superuser.username}" muvaffaqiyatli yaratildi!')
            else:
                for field, errors in superuser_form.errors.items():
                    for error in errors:
                        messages.error(request, f"Superfoydalanuvchi yaratishda xato - {field}: {error}")
                messages.error(request, 'Superfoydalanuvchi yaratishda xato yuz berdi.')
        
        return redirect('settings')

    else:
        profile_form = AdminUserUpdateForm(instance=request.user)
        password_form = AdminPasswordChangeForm(user=request.user)
        admin_user_form = AdminUserCreationForm()
        superuser_form = SuperuserCreationForm()
    
    context['profile_form'] = profile_form
    context['password_form'] = password_form
    context['admin_user_form'] = admin_user_form
    context['superuser_form'] = superuser_form
    return render(request, 'dashboard/settings_content.html', context)


def logged_out_view(request):
    return render(request, 'logged_out.html')