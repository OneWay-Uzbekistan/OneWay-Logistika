from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.db import models
from django.db.models import Count, F, Q, Sum, Case, When, Value
from django.db.models.functions import TruncMonth, TruncDay, Cast, Coalesce
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib import messages
from decimal import Decimal

# websockets
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from api.serializers import AssignedTaskSerializer

from .models import AdminUser, DriverProfile, Truck, ManualTruck, Load, Task, Client, CompanySettings, SalaryPayment, LandingPageContent, TelegramBotSettings
from .forms import TruckForm, ManualTruckForm, AdminUserUpdateForm, AdminUserEditForm, AdminPasswordChangeForm, AdminUserCreationForm, SuperuserCreationForm, LoadForm, CompanySettingsForm, LandingPageContentForm, PublicLoadForm, TelegramBotSettingsForm

def public_add_load_success(request):
    """
    Displays a success message after a load is publicly submitted.
    """
    return render(request, 'public_add_load_success.html')

def public_add_load(request):
    """
    Provides a public form for anyone to add a new load.
    """
    if request.method == 'POST':
        form = PublicLoadForm(request.POST)
        if form.is_valid():
            form.save()
            # Redirect to a new success page
            return redirect('public_add_load_success')
        else:
            # If the form is invalid, re-render the page with the form and errors
            messages.error(request, "Iltimos, barcha maydonlarni to'g'ri to'ldiring.")
    else:
        form = PublicLoadForm()

    return render(request, 'public_add_load.html', {'form': form})

# Utility function for permission checks
def permission_required(roles, redirect_url='login'):
    def decorator(view_func):
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, "Iltimos, tizimga kiring.")
                return HttpResponseRedirect(reverse('login'))
            if request.user.role not in roles:
                messages.error(request, "Sizda bu sahifaga kirish huquqi yo'q.")
                return HttpResponseRedirect(reverse(redirect_url))
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator

@login_required
@permission_required(['SUPERUSER'])
def manual_trucks_list(request):
    context = get_common_dashboard_context(request)
    
    # Query using the correct database
    truck_list = ManualTruck.objects.using('manual_trucks_db').all().order_by('full_name')

    search_query = request.GET.get('search', '')
    if search_query:
        truck_list = truck_list.filter(
            Q(full_name__icontains=search_query) | 
            Q(phone_number__icontains=search_query) |
            Q(truck_type__icontains=search_query)
        )

    paginator = Paginator(truck_list, 10)
    page_number = request.GET.get('page')
    trucks = paginator.get_page(page_number)

    context.update({
        'trucks': trucks,
        'search_query': search_query,
    })
    return render(request, 'dashboard/manual_trucks_content.html', context)


@login_required
@permission_required(['SUPERUSER'])
def manual_truck_create(request):
    context = get_common_dashboard_context(request)
    if request.method == 'POST':
        form = ManualTruckForm(request.POST)
        if form.is_valid():
            # Save the object to the 'manual_trucks_db'
            form.save(commit=False).save(using='manual_trucks_db')
            messages.success(request, 'Qo\'lbola yuk mashinasi muvaffaqiyatli qo\'shildi!')
            return redirect('manual_trucks_list')
        else:
            messages.error(request, 'Yuk mashinasini qo\'shishda xato yuz berdi.')
    else:
        form = ManualTruckForm()
    context['form'] = form
    return render(request, 'dashboard/manual_truck_form.html', context)


@login_required
@permission_required(['SUPERUSER'])
def edit_manual_truck(request, pk):
    context = get_common_dashboard_context(request)
    truck = get_object_or_404(ManualTruck.objects.using('manual_trucks_db'), pk=pk)
    if request.method == 'POST':
        form = ManualTruckForm(request.POST, instance=truck)
        if form.is_valid():
            truck_instance = form.save(commit=False)
            truck_instance.save(using='manual_trucks_db')
            messages.success(request, 'Qo\'lbola yuk mashinasi muvaffaqiyatli tahrirlandi!')
            return redirect('manual_trucks_list')
        else:
            messages.error(request, 'Yuk mashinasini tahrirlashda xato yuz berdi.')
    else:
        form = ManualTruckForm(instance=truck)
    context['form'] = form
    context['truck'] = truck # Pass truck instance for more context in template
    return render(request, 'dashboard/manual_truck_form.html', context)


@login_required
@permission_required(['SUPERUSER'])
def delete_manual_truck(request, pk):
    truck = get_object_or_404(ManualTruck.objects.using('manual_trucks_db'), pk=pk)
    if request.method == 'POST':
        truck.delete(using='manual_trucks_db')
        messages.success(request, f'"{truck.full_name}" nomli qo\'lbola yuk mashinasi muvaffaqiyatli o\'chirildi.')
        return redirect('manual_trucks_list')
    # It's better to redirect or show a confirmation page, not just fall through
    return redirect('manual_trucks_list')


def landing_page(request):
    """
    Renders the landing page with dynamic content.
    """
    content = LandingPageContent.load()
    return render(request, 'index.html', {'content': content})

from django.http import HttpResponse

def privacy_policy_view(request, lang_code='uz'): # Default to 'uz'
    """
    Renders the privacy policy page based on the language code.
    """
    response = render(request, 'privacy_policy.html', {'lang_code': lang_code})
    response['ngrok-skip-browser-warning'] = 'true'
    return response

# Helper function to get common dashboard context
def get_common_dashboard_context(request):
    admin_users = AdminUser.objects.all()
    driver_profiles = DriverProfile.objects.all()

    company_settings, created = CompanySettings.objects.get_or_create(pk=1)
    profit_percentage = company_settings.profit_percentage / Decimal('100')

    truck_list_all = Truck.objects.select_related('driver_profile').all().order_by('license_plate')
    total_trucks = truck_list_all.count()
    active_trucks = truck_list_all.filter(is_active=True).count()
    inactive_trucks = total_trucks - active_trucks

    # Calculations are now based on PAID tasks
    paid_tasks_for_dashboard = Task.objects.filter(status='COMPLETED', paid=True)
    paid_loads_count_dashboard = paid_tasks_for_dashboard.count()

    total_turnover_dashboard = paid_tasks_for_dashboard.aggregate(sum_price=Sum('price'))['sum_price'] or Decimal('0.00')
    total_company_gross_revenue_dashboard = paid_tasks_for_dashboard.aggregate(sum_share=Sum('company_share'))['sum_share'] or Decimal('0.00')

    total_dispatcher_payout_dashboard = total_company_gross_revenue_dashboard * (Decimal('1.0') - profit_percentage)
    total_company_net_profit_dashboard = total_company_gross_revenue_dashboard * profit_percentage

    # New calculation for unpaid company share (debt)
    unpaid_tasks = Task.objects.filter(status='COMPLETED', paid=False)
    total_unpaid_company_share = unpaid_tasks.aggregate(sum_share=Sum('company_share'))['sum_share'] or Decimal('0.00')

    blocked_driver_profiles = DriverProfile.objects.filter(is_blocked=True).count()
    
    admin_user_full_name = request.user.full_name if request.user.full_name else request.user.username
    admin_user_email = request.user.email
    admin_user_profile_picture_url = request.user.profile_picture.url if request.user.profile_picture and request.user.profile_picture.name else None

    truck_status_chart_data = {
        'labels': ['Faol', 'Nofaol'],
        'data': [active_trucks, inactive_trucks]
    }

    context = {
        'admin_users': admin_users,
        'driver_profiles': driver_profiles,
        'total_trucks': total_trucks,
        'active_trucks': active_trucks,
        'inactive_trucks': inactive_trucks,
        'completed_loads_count': paid_loads_count_dashboard, # Renamed for clarity
        'blocked_driver_profiles': blocked_driver_profiles,
        'admin_user_full_name': admin_user_full_name,
        'admin_user_email': admin_user_email,
        'admin_user_profile_picture_url': admin_user_profile_picture_url,
        'profit_percentage': company_settings.profit_percentage,
        'total_turnover_dashboard': total_turnover_dashboard,
        'total_company_gross_revenue_dashboard': total_company_gross_revenue_dashboard,
        'total_dispatcher_payout_dashboard': total_dispatcher_payout_dashboard,
        'total_company_net_profit_dashboard': total_company_net_profit_dashboard,
        'total_unpaid_company_share': total_unpaid_company_share, # Added for new requirement
        'truck_status_chart_data': truck_status_chart_data,
    }
    return context


@login_required
def dashboard(request):
    """
    Acts as a router to redirect users to the correct dashboard
    based on their role.
    Also, auto-corrects the role for superusers if it's not set correctly.
    """
    # Auto-correct role for superusers created via createsuperuser
    if request.user.is_superuser and request.user.role != 'SUPERUSER':
        request.user.role = 'SUPERUSER'
        request.user.save()

    if request.user.role == 'SUPERUSER':
        # --- SUPERUSER Dashboard Logic ---
        context = get_common_dashboard_context(request)
        one_week_ago = timezone.now().date() - timezone.timedelta(days=7)
        weekly_completed_tasks = Task.objects.filter(status='COMPLETED', paid=True, date__gte=one_week_ago)
        
        weekly_aggregates = weekly_completed_tasks.aggregate(
            weekly_turnover=Coalesce(Sum('price'), Decimal('0.00')),
            weekly_company_gross_revenue=Coalesce(Sum('company_share'), Decimal('0.00'))
        )
        
        weekly_turnover = weekly_aggregates['weekly_turnover']
        weekly_company_gross_revenue = weekly_aggregates['weekly_company_gross_revenue']

        # Calculate weekly dispatcher payout and company net profit
        profit_percentage = context.get('profit_percentage', Decimal('0.0')) / Decimal('100')
        weekly_dispatcher_payout = weekly_company_gross_revenue * (Decimal('1.0') - profit_percentage)
        weekly_company_net_profit = weekly_company_gross_revenue * profit_percentage
        
        context['weekly_summary_chart_data'] = {
            'labels': ['Jami Aylanma', 'Kompaniya Yalpi Ulushi', 'Dispatcher Maoshi', 'Kompaniya Sof Foydasi'],
            'data': [float(weekly_turnover), float(weekly_company_gross_revenue), float(weekly_dispatcher_payout), float(weekly_company_net_profit)],
        }
        
        context['recent_tasks'] = Task.objects.select_related('truck__driver_profile', 'load', 'created_by').order_by('-date')[:5]
        context['top_driver_profiles'] = DriverProfile.objects.annotate(task_count=Count('trucks__task')).order_by('-task_count')[:3]
        
        # Pass total turnover for dashboard
        context['total_turnover'] = context['total_turnover_dashboard']
        context['total_company_revenue'] = context['total_company_gross_revenue_dashboard']
        context['total_dispatcher_payout'] = context['total_dispatcher_payout_dashboard']
        context['total_company_net_profit'] = context['total_company_net_profit_dashboard']

        # Manual Truck Status for new chart
        manual_trucks_all = ManualTruck.objects.using('manual_trucks_db').all()
        manual_active_trucks = manual_trucks_all.filter(status='AVAILABLE').count()
        manual_busy_trucks = manual_trucks_all.filter(status='BUSY').count()

        context['manual_truck_status_chart_data'] = {
            'labels': ['Bo\'sh', 'Band'],
            'data': [manual_active_trucks, manual_busy_trucks]
        }

        return render(request, 'dashboard/dashboard_content.html', context)
    
    elif request.user.role == 'DISPATCHER':
        # Dispatchers are redirected to the shippers list
        return redirect('shippers_list')
        
    elif request.user.role == 'LOAD_FINDER':
        # Load finders are also redirected to the shippers list
        return redirect('shippers_list')
        
    else:
        # Default fallback for any other case
        return redirect('login')


@login_required
@permission_required(['SUPERUSER'])
def manage_landing_page(request):
    """
    View to manage the content of the landing page.
    """
    content = LandingPageContent.load()
    if request.method == 'POST':
        form = LandingPageContentForm(request.POST, request.FILES, instance=content)
        if form.is_valid():
            form.save()
            context = get_common_dashboard_context(request)
            context['form'] = form
            return render(request, 'dashboard/landing_page_management.html', context)
        else:
            context = get_common_dashboard_context(request)
            context['form'] = form
            return render(request, 'dashboard/landing_page_management.html', context)
    else:
        form = LandingPageContentForm(instance=content)

    context = get_common_dashboard_context(request)
    context['form'] = form
    return render(request, 'dashboard/landing_page_management.html', context)


@login_required
@permission_required(['SUPERUSER'])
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
        if status_filter == 'Faol':
            truck_list = truck_list.filter(is_active=True)
        elif status_filter == 'Faol emas':
            truck_list = truck_list.filter(is_active=False)
        elif status_filter == 'Bloklangan':
            truck_list = truck_list.filter(driver_profile__is_blocked=True)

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
@permission_required(['SUPERUSER'])
def drivers_list(request):
    context = get_common_dashboard_context(request)

    driver_list = DriverProfile.objects.all().order_by('full_name')

    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', 'all')

    if search_query:
        driver_list = driver_list.filter(
            Q(full_name__icontains=search_query) | 
            Q(phone_number__icontains=search_query)
        )
    
    if status_filter != 'all':
        if status_filter == 'Bloklangan':
            driver_list = driver_list.filter(is_blocked=True)
        elif status_filter == 'Aktiv':
            driver_list = driver_list.filter(is_blocked=False)

    paginator = Paginator(driver_list, 15) # Show 15 drivers per page
    page_number = request.GET.get('page')
    drivers = paginator.get_page(page_number)

    context.update({
        'drivers': drivers,
        'filters': {
            'search': search_query,
            'status': status_filter,
        }
    })
    return render(request, 'dashboard/drivers_list.html', context)



@login_required
@permission_required(['SUPERUSER'])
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
@permission_required(['SUPERUSER'])
def delete_truck(request, pk):
    truck = get_object_or_404(Truck, pk=pk)
    if request.method == 'POST':
        truck.delete()
        messages.success(request, f'"{truck.license_plate}" raqamli yuk mashinasi muvaffaqiyatli o\'chirildi.')
        return redirect('trucks_list')
    return redirect('trucks_list') # Redirect if not a POST request


@login_required
@permission_required(['SUPERUSER'])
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
@permission_required(['SUPERUSER'])
def delete_load(request, pk):
    load = get_object_or_404(Load, pk=pk)
    if request.method == 'POST':
        load.delete()
        messages.success(request, f'"{load.name}" yuk muvaffaqiyatli o\'chirildi.')
        return redirect('shippers_list')
    return redirect('shippers_list') # Redirect if not a POST request


@login_required
@permission_required(['SUPERUSER'])
def block_driver(request, driver_id):
    driver = get_object_or_404(DriverProfile, id=driver_id)
    driver.is_blocked = True
    driver.save(update_fields=['is_blocked'])
    
    # Send WebSocket notification
    channel_layer = get_channel_layer()
    group_name = f'driver_notifications_{driver.id}'
    message = {'type': 'driver_status_update', 'is_blocked': True}
    async_to_sync(channel_layer.group_send)(
        group_name,
        {'type': 'driver_status_update', 'message': message}
    )
    
    messages.success(request, f'{driver.full_name} bloklandi.')
    return redirect('trucks_list')


@login_required
@permission_required(['SUPERUSER'])
def unblock_driver(request, driver_id):
    driver = get_object_or_404(DriverProfile, id=driver_id)
    driver.is_blocked = False
    driver.save(update_fields=['is_blocked'])

    # Send WebSocket notification
    channel_layer = get_channel_layer()
    group_name = f'driver_notifications_{driver.id}'
    message = {'type': 'driver_status_update', 'is_blocked': False}
    async_to_sync(channel_layer.group_send)(
        group_name,
        {'type': 'driver_status_update', 'message': message}
    )

    messages.success(request, f'{driver.full_name} blokdan chiqarildi.')
    return redirect('trucks_list')


@login_required
@permission_required(['SUPERUSER'])
def delete_driver(request, driver_id):
    if request.method == 'POST':
        driver = get_object_or_404(DriverProfile, id=driver_id)
        driver_name = driver.full_name
        # O'chirishdan oldin bog'liq bo'lgan Truck obyektlaridagi havolani tozalash
        Truck.objects.filter(driver_profile=driver).update(driver_profile=None)
        driver.delete()
        messages.success(request, f'Haydovchi "{driver_name}" muvaffaqiyatli o\'chirildi.')
    return redirect('trucks_list')




@login_required
@permission_required(['SUPERUSER'])
def activate_worker(request, pk):
    worker = get_object_or_404(AdminUser, pk=pk)
    if request.method == 'POST':
        worker.is_active = True
        worker.save()
        messages.success(request, f'Ishchi "{worker.username}" muvaffaqiyatli faollashtirildi.')
        return redirect('workers_list')
    return redirect('workers_list') # Redirect if not a POST request


@login_required
@permission_required(['SUPERUSER', 'DISPATCHER', 'LOAD_FINDER'])
def map_view(request):
    context = get_common_dashboard_context(request)
    truck_list_all = Truck.objects.select_related('driver_profile').all()
    trucks_for_map = list(truck_list_all.values('id', 'license_plate', 'latitude', 'longitude', 'vehicle_type', 'driver_profile__full_name', 'driver_profile__phone_number', 'is_active', 'driver_profile__is_blocked')) # Include is_active and is_blocked

    drivers_list_all = DriverProfile.objects.filter(latitude__isnull=False, longitude__isnull=False)
    drivers_for_map = list(drivers_list_all.values('id', 'full_name', 'phone_number', 'latitude', 'longitude', 'is_blocked', 'status')) # Include is_blocked and status

    context['trucks_for_map'] = trucks_for_map
    context['drivers_for_map'] = drivers_for_map
    return render(request, 'dashboard/map_content.html', context)


from api.consumers import redis_conn

@login_required
@permission_required(['SUPERUSER', 'DISPATCHER', 'LOAD_FINDER'])
def shippers_list(request):
    context = get_common_dashboard_context(request)
    load_form = LoadForm() # Initialize the form

    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'edit_load':
            load_id = request.POST.get('load_id')
            load_instance = get_object_or_404(Load, id=load_id)
            load_form = LoadForm(request.POST, instance=load_instance)
            if load_form.is_valid():
                load_form.save()
                messages.success(request, f"Yuk #{load_id} muvaffaqiyatli tahrirlandi!")
                return redirect('shippers_list')
            else:
                messages.error(request, 'Yukni tahrirlashda xato yuz berdi. Iltimos, ma\'lumotlarni tekshiring.')
        
        else: # Default action is 'create_load'
            load_form = LoadForm(request.POST)
            if load_form.is_valid():
                new_load = load_form.save()
                messages.success(request, 'Yuk muvaffaqiyatli qo\'shildi!')
                # WebSocket broadcast for new load creation
                channel_layer = get_channel_layer()
                from api.serializers import LoadSerializer
                async_to_sync(channel_layer.group_send)(
                    'shippers_room',
                    {
                        'type': 'load_created',
                        'load': LoadSerializer(new_load).data
                    }
                )
                return redirect('shippers_list')
            else:
                messages.error(request, 'Yuk qo\'shishda xato yuz berdi. Iltimos, barcha maydonlarni to\'g\'ri to\'ldiring.')
                load_form = LoadForm()

    # --- New Logic with Redis for locks ---
    # 1. Get all active loads from the database
    available_loads = list(Load.objects.filter(is_active=True).select_related('client').order_by('name'))
    
    # 2. Get lock info from Redis and attach it to each load object
    if available_loads:
        load_ids = [str(load.id) for load in available_loads]
        redis_keys = [f"load_lock:{load_id}" for load_id in load_ids]
        lock_values = redis_conn.mget(redis_keys)
        
        # Create a dictionary of locks for quick lookup
        locks_info = {load_id: value for load_id, value in zip(load_ids, lock_values) if value}

        # 3. Attach lock info to each load object and filter if necessary
        loads_to_render = []
        for load in available_loads:
            load_id_str = str(load.id)
            lock_value = locks_info.get(load_id_str)
            if lock_value:
                parts = lock_value.split(':', 1)
                lock_user_id = int(parts[0])
                # Only show loads locked by the current user or unlocked loads
                if lock_user_id == request.user.id:
                    load.locked_by_id = lock_user_id
                    load.locked_by_name = parts[1] if len(parts) > 1 else 'Noma\'lum'
                    loads_to_render.append(load)
            else:
                # Load is not locked, so it's visible to everyone
                load.locked_by_id = None
                load.locked_by_name = None
                loads_to_render.append(load)
        context['available_loads'] = loads_to_render
    else:
        context['available_loads'] = []
    # --- End of New Logic ---
    
    context['assigned_tasks'] = Task.objects.filter(status='ASSIGNED').select_related('truck__driver_profile', 'load', 'client').order_by('-date')
    context['trucks'] = Truck.objects.all() # Needed for assignment form
    context['load_form'] = load_form
    # Add current user's info for WebSocket script
    context['current_user_id'] = request.user.id
    context['current_user_name'] = request.user.full_name
    return render(request, 'dashboard/shippers_content.html', context)


@login_required
@permission_required(['SUPERUSER', 'DISPATCHER'])
def assigned_tasks_list(request):
    context = get_common_dashboard_context(request)
    search_query = request.GET.get('search', '')
    
    tasks_query = Task.objects.filter(
        status__in=['ASSIGNED', 'CANCELLED_BY_DRIVER']
    ).select_related('truck__driver_profile', 'load__client', 'created_by').order_by('-date', '-id')

    if not request.user.is_superuser:
        tasks_query = tasks_query.filter(created_by=request.user)

    if search_query:
        tasks_query = tasks_query.filter(
            Q(truck__license_plate__icontains=search_query) |
            Q(truck__driver_profile__phone_number__icontains=search_query) |
            Q(truck__driver_profile__full_name__icontains=search_query) |
            Q(load__client__name__icontains=search_query) |
            Q(load__client__number__icontains=search_query) |
            Q(created_by__full_name__icontains=search_query) |
            Q(created_by__phone_number__icontains=search_query)
        )

    tasks_list = list(tasks_query)
    
    # --- Optimization to fix N+1 query ---
    # 1. Collect all manual_truck_ids from the tasks
    manual_truck_ids = [task.manual_truck_id for task in tasks_list if task.is_manual and task.manual_truck_id is not None]
    
    if manual_truck_ids:
        # 2. Fetch all required ManualTruck objects in a single query
        manual_trucks = ManualTruck.objects.using('manual_trucks_db').filter(id__in=manual_truck_ids)
        # 3. Create a dictionary for fast lookups
        manual_trucks_map = {truck.id: truck for truck in manual_trucks}
    else:
        manual_trucks_map = {}

    # 4. Attach the details to each task object
    for task in tasks_list:
        if task.is_manual and task.manual_truck_id is not None:
            task.manual_truck_details = manual_trucks_map.get(task.manual_truck_id)
        else:
            task.manual_truck_details = None
    # --- End of Optimization ---

    context['assigned_tasks'] = tasks_list
    context['search_query'] = search_query
    return render(request, 'dashboard/assigned_tasks_content.html', context)


@login_required
@permission_required(['SUPERUSER', 'DISPATCHER'])
def assign_truck(request):
    if request.method == 'POST':
        load_id = request.POST.get('load_id')
        truck_id = request.POST.get('truck_id')
        
        load = get_object_or_404(Load, id=load_id)
        truck = get_object_or_404(Truck, id=truck_id)
        
        new_task = Task.objects.create(
            truck=truck,
            client=load.client,
            load=load,
            date=timezone.now().date(),
            created_by=request.user  # Assign the current user
        )
        
        load.is_active = False
        load.save()
        
        messages.success(request, f'Yuk #{load.id} muvaffaqiyatli {truck.license_plate} raqamli mashinaga biriktirildi.')
        return redirect('shippers_list')
    return redirect('shippers_list')


@login_required
@permission_required(['SUPERUSER'])
def reports_view(request):
    context = get_common_dashboard_context(request)
    
    # Base queryset for tasks
    tasks_query = Task.objects.select_related('truck__driver_profile', 'client', 'load')

    # Filtering logic for reports based on date range
    start_date_str = request.GET.get('start_date')
    end_date_str = request.GET.get('end_date')

    if start_date_str:
        start_date = timezone.datetime.strptime(start_date_str, '%Y-%m-%d').date()
        tasks_query = tasks_query.filter(date__gte=start_date)
    if end_date_str:
        end_date = timezone.datetime.strptime(end_date_str, '%Y-%m-%d').date()
        tasks_query = tasks_query.filter(date__lte=end_date)
    
    # --- Start DB-based Aggregation for summary cards ---
    completed_filtered_tasks = tasks_query.filter(status='COMPLETED', paid=True)

    aggregation_results = completed_filtered_tasks.aggregate(
        total_turnover=Coalesce(Sum('price'), Decimal('0.00')),
        total_company_revenue=Coalesce(Sum('company_share'), Decimal('0.00'))
    )
    
    unpaid_filtered_tasks = tasks_query.filter(status='COMPLETED', paid=False)
    total_unpaid_company_share_filtered = unpaid_filtered_tasks.aggregate(sum_share=Sum('company_share'))['sum_share'] or Decimal('0.00')

    # Calculate all financial metrics based on real aggregated data
    total_turnover = aggregation_results['total_turnover']
    total_company_gross_revenue = aggregation_results['total_company_revenue']
    
    company_settings, created = CompanySettings.objects.get_or_create(pk=1)
    profit_percentage = company_settings.profit_percentage / Decimal('100')

    total_company_net_profit = total_company_gross_revenue * profit_percentage
    total_dispatcher_payout = total_company_gross_revenue * (Decimal('1.0') - profit_percentage)

    context.update({
        'total_turnover': total_turnover,
        'total_company_gross_revenue': total_company_gross_revenue,
        'total_dispatcher_payout': total_dispatcher_payout,
        'total_company_net_profit': total_company_net_profit,
        'completed_loads_count': completed_filtered_tasks.count(),
        'total_unpaid_company_share': total_unpaid_company_share_filtered,
    })

    # --- Chart data generation ---
    chart_granularity = request.GET.get('chart_granularity', 'per_task') # Default to per_task
    context['active_granularity'] = chart_granularity
    
    chart_data = {'labels': [], 'datasets': []}

    if chart_granularity == 'per_task':
        tasks_for_chart = completed_filtered_tasks.order_by('date', 'id')
        labels = [f"#{task.id}" for task in tasks_for_chart]
        turnover_data = [float(task.price) for task in tasks_for_chart]
        company_revenue_data = [float(task.company_share) for task in tasks_for_chart]
        chart_data = {
            'labels': labels,
            'datasets': [
                {'label': 'Jami Narx (Aylanma)', 'data': turnover_data, 'borderColor': 'rgba(75, 192, 192, 1)', 'backgroundColor': 'rgba(75, 192, 192, 0.2)'},
                {'label': 'Kompaniya Daromadi', 'data': company_revenue_data, 'borderColor': 'rgba(54, 162, 235, 1)', 'backgroundColor': 'rgba(54, 162, 235, 0.2)'},
            ]
        }
    elif chart_granularity == 'daily':
        selected_date_str = request.GET.get('start_date')
        if not selected_date_str:
            selected_date_str = timezone.now().strftime('%Y-%m-%d')
            
        selected_date = timezone.datetime.strptime(selected_date_str, '%Y-%m-%d').date()
        
        tasks_for_day = completed_filtered_tasks.filter(date=selected_date).order_by('id')

        labels = []
        turnover_data = []
        company_gross_share_data = []
        dispatcher_payout_data = []
        company_net_profit_data = []

        cumulative_turnover = Decimal('0.00')
        cumulative_company_gross_share = Decimal('0.00')
        cumulative_dispatcher_payout = Decimal('0.00')
        cumulative_company_net_profit = Decimal('0.00')

        company_settings, created = CompanySettings.objects.get_or_create(pk=1)
        profit_percentage = company_settings.profit_percentage / Decimal('100')

        for i, task in enumerate(tasks_for_day):
            current_turnover = task.price or Decimal('0.0')
            current_company_share_gross = task.company_share or Decimal('0.0')
            
            current_company_net_profit_single_task = current_company_share_gross * profit_percentage
            current_dispatcher_payout_single_task = current_company_share_gross * (Decimal('1.0') - profit_percentage)

            cumulative_turnover += current_turnover
            cumulative_company_gross_share += current_company_share_gross
            cumulative_dispatcher_payout += current_dispatcher_payout_single_task
            cumulative_company_net_profit += current_company_net_profit_single_task

            labels.append(f"#{task.id}") # Label each step with task ID
            turnover_data.append(float(cumulative_turnover))
            company_gross_share_data.append(float(cumulative_company_gross_share))
            dispatcher_payout_data.append(float(cumulative_dispatcher_payout))
            company_net_profit_data.append(float(cumulative_company_net_profit))

        chart_data = {
            'labels': labels,
            'datasets': [
                {'label': 'Jami Aylanma', 'data': turnover_data, 'borderColor': 'rgba(75, 192, 192, 1)', 'backgroundColor': 'rgba(75, 192, 192, 0.5)', 'fill': True},
                {'label': 'Kompaniya Yalpi Ulushi', 'data': company_gross_share_data, 'borderColor': 'rgba(54, 162, 235, 1)', 'backgroundColor': 'rgba(54, 162, 235, 0.5)', 'fill': True},
                {'label': 'Dispatcher Maoshi', 'data': dispatcher_payout_data, 'borderColor': 'rgba(255, 206, 86, 1)', 'backgroundColor': 'rgba(255, 206, 86, 0.5)', 'fill': True},
                {'label': 'Kompaniya Sof Foydasi', 'data': company_net_profit_data, 'borderColor': 'rgba(153, 102, 255, 1)', 'backgroundColor': 'rgba(153, 102, 255, 0.5)', 'fill': True}
            ]
        }
    else: # Monthly or other grouping
        trunc_kind = TruncMonth
        date_format = '%b %Y'

        grouped_data = completed_filtered_tasks.annotate(
            period=trunc_kind('date')
        ).values('period').annotate(
            turnover=Coalesce(Sum('price'), Decimal('0.00')),
            company_revenue=Coalesce(Sum('company_share'), Decimal('0.00')),
        ).order_by('period')

        labels = [item['period'].strftime(date_format) for item in grouped_data]
        turnover_data = [float(item['turnover']) for item in grouped_data]
        company_revenue_data = [float(item['company_revenue']) for item in grouped_data]

        chart_data = {
            'labels': labels,
            'datasets': [
                {'label': 'Jami Narx (Aylanma)', 'data': turnover_data, 'borderColor': 'rgba(75, 192, 192, 1)', 'backgroundColor': 'rgba(75, 192, 192, 0.2)'},
                {'label': 'Kompaniya Daromadi', 'data': company_revenue_data, 'borderColor': 'rgba(54, 162, 235, 1)', 'backgroundColor': 'rgba(54, 162, 235, 0.2)'}
            ]
        }
    context['chart_data'] = chart_data

    # --- Detailed tasks list for the table ---
    detailed_tasks = list(tasks_query.order_by('-date'))
    for task in detailed_tasks:
        if task.is_manual and task.manual_truck_id is not None:
            try:
                task.manual_truck_details = ManualTruck.objects.using('manual_trucks_db').get(id=task.manual_truck_id)
            except ManualTruck.DoesNotExist:
                task.manual_truck_details = None
    
        task.driver_payout = task.price - task.company_share
    context['tasks'] = detailed_tasks

    return render(request, 'dashboard/reports_content.html', context)

@login_required
@permission_required(['SUPERUSER'])
def debtors_management_view(request):
    context = get_common_dashboard_context(request)
    search_query = request.GET.get('search', '')

    # --- Debtors Query ---
    debtors_query = Task.objects.filter(status='COMPLETED', paid=False).select_related(
        'truck', 'truck__driver_profile', 'load', 'load__client', 'created_by'
    ).order_by('-date', '-id')

    if search_query:
        debtors_query = debtors_query.filter(
            Q(truck__license_plate__icontains=search_query) |
            Q(truck__driver_profile__phone_number__icontains=search_query) |
            Q(truck__driver_profile__full_name__icontains=search_query) |
            Q(load__client__name__icontains=search_query) |
            Q(load__client__number__icontains=search_query) |
            Q(created_by__full_name__icontains=search_query) |
            Q(created_by__phone_number__icontains=search_query)
        )
    
    debtor_tasks_list = list(debtors_query)
    # Post-process for manual trucks
    for task in debtor_tasks_list:
        if task.is_manual and task.manual_truck_id is not None:
            try:
                task.manual_truck_details = ManualTruck.objects.using('manual_trucks_db').get(id=task.manual_truck_id)
            except ManualTruck.DoesNotExist:
                task.manual_truck_details = None

    # --- Unpaid (Written-off) Query ---
    unpaid_query = Task.objects.filter(status='UNPAID').select_related(
        'truck', 'truck__driver_profile', 'load', 'load__client', 'created_by'
    ).order_by('-date', '-id')

    if search_query:
        unpaid_query = unpaid_query.filter(
            Q(truck__license_plate__icontains=search_query) |
            Q(truck__driver_profile__phone_number__icontains=search_query) |
            Q(truck__driver_profile__full_name__icontains=search_query) |
            Q(load__client__name__icontains=search_query) |
            Q(load__client__number__icontains=search_query) |
            Q(created_by__full_name__icontains=search_query) |
            Q(created_by__phone_number__icontains=search_query)
        )

    unpaid_tasks_list = list(unpaid_query)
    # Post-process for manual trucks
    for task in unpaid_tasks_list:
        if task.is_manual and task.manual_truck_id is not None:
            try:
                task.manual_truck_details = ManualTruck.objects.using('manual_trucks_db').get(id=task.manual_truck_id)
            except ManualTruck.DoesNotExist:
                task.manual_truck_details = None

    # --- Aggregations ---
    debtors_total_share = sum(task.company_share for task in debtor_tasks_list if task.company_share)
    unpaid_total_share = sum(task.company_share for task in unpaid_tasks_list if task.company_share)

    context.update({
        'debtor_tasks': debtor_tasks_list,
        'unpaid_tasks': unpaid_tasks_list,
        'debtors_total_share': debtors_total_share,
        'unpaid_total_share': unpaid_total_share,
        'debtors_count': len(debtor_tasks_list),
        'unpaid_count': len(unpaid_tasks_list),
        'search_query': search_query,
    })

    return render(request, 'dashboard/debtors_management.html', context)


@login_required
@permission_required(['SUPERUSER'])
def history_list_view(request):
    context = get_common_dashboard_context(request)
    search_query = request.GET.get('search', '')

    paid_tasks_query = Task.objects.filter(status='COMPLETED', paid=True).select_related(
        'truck', 'truck__driver_profile', 'load', 'load__client', 'created_by'
    ).order_by('-date', '-id')

    if search_query:
        paid_tasks_query = paid_tasks_query.filter(
            Q(truck__license_plate__icontains=search_query) |
            Q(truck__driver_profile__phone_number__icontains=search_query) |
            Q(truck__driver_profile__full_name__icontains=search_query) |
            Q(load__client__name__icontains=search_query) |
            Q(load__client__number__icontains=search_query) |
            Q(created_by__full_name__icontains=search_query) |
            Q(created_by__phone_number__icontains=search_query)
        )

    paid_tasks_list = list(paid_tasks_query)
    for task in paid_tasks_list:
        if task.is_manual and task.manual_truck_id is not None:
            try:
                task.manual_truck_details = ManualTruck.objects.using('manual_trucks_db').get(id=task.manual_truck_id)
            except ManualTruck.DoesNotExist:
                task.manual_truck_details = None

    context['paid_tasks'] = paid_tasks_list
    context['search_query'] = search_query
    return render(request, 'dashboard/history_list.html', context)


@login_required
@permission_required(['SUPERUSER'])
def workers_list(request):
    context = get_common_dashboard_context(request)
    if request.method == 'POST':
        form = AdminUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Yangi ishchi muvaffaqiyatli qo\'shildi!')
            return redirect('workers_list')
        else:
            messages.error(request, 'Ishchi qo\'shishda xatolik yuz berdi. Iltimos, ma\'lumotlarni tekshiring.')
    else:
        form = AdminUserCreationForm()

    context['form'] = form
    context['workers'] = AdminUser.objects.filter(is_superuser=False)
    return render(request, 'dashboard/workers_list.html', context)

@login_required
@permission_required(['SUPERUSER'])
def edit_worker(request, pk):
    worker = get_object_or_404(AdminUser, pk=pk, is_superuser=False)
    if request.method == 'POST':
        form = AdminUserEditForm(request.POST, instance=worker)
        if form.is_valid():
            form.save()
            messages.success(request, 'Ishchi muvaffaqiyatli tahrirlandi!')
            return redirect('workers_list')
        else:
            messages.error(request, 'Tahrirlashda xatolik yuz berdi.')
    else:
        form = AdminUserEditForm(instance=worker)

    context = get_common_dashboard_context(request)
    context['form'] = form
    context['worker'] = worker
    return render(request, 'dashboard/worker_edit.html', context)

@login_required
@permission_required(['SUPERUSER'])
def delete_worker(request, pk):
    worker = get_object_or_404(AdminUser, pk=pk, is_superuser=False)
    if request.method == 'POST':
        # Instead of deleting, we deactivate the user to preserve records
        worker.is_active = False
        worker.save()
        messages.success(request, f'Ishchi "{worker.username}" muvaffaqiyatli o\'chirildi (nofaol holatga o\'tkazildi).')
        return redirect('workers_list')
    # If it\'s a GET request, it\'s better to redirect or show a confirmation page
    return redirect('workers_list')


@login_required
@permission_required(['SUPERUSER'])
def mark_task_as_paid_view(request, task_id):
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id)

        # Check if the driver was blocked for this task
        if task.truck and task.truck.driver_profile:
            driver = task.truck.driver_profile
            block_reason_str = f"To'lanmagan vazifa #{task.id} tufayli bloklandi."
            if driver.is_blocked and driver.block_reason == block_reason_str:
                driver.is_blocked = False
                driver.block_reason = "" # Clear the reason
                driver.save()
                messages.info(request, f"Haydovchi {driver.full_name} blokdan chiqarildi.")
        
        task.paid = True
        if task.status == 'UNPAID':
            task.status = 'COMPLETED' # Move it back to the regular completed flow
        task.save(update_fields=['paid', 'status', 'completed_at'])
        
        messages.success(request, f"Chek #{task.id} uchun to'lov qabul qilindi.")
    # Redirect back to the main debtors/unpaid management page
    return redirect('debtors_management')


@login_required
@permission_required(['SUPERUSER'])
def mark_task_as_unpaid_view(request, task_id):
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id)
        
        # Block driver if the checkbox was checked
        if 'block_driver' in request.POST:
            if task.truck and task.truck.driver_profile:
                driver = task.truck.driver_profile
                driver.is_blocked = True
                # You might want to add a reason for blocking
                driver.block_reason = f"To'lanmagan vazifa #{task.id} tufayli bloklandi."
                driver.save(update_fields=['is_blocked', 'block_reason'])
                messages.warning(request, f"Haydovchi {driver.full_name} bloklandi.")

        # Mark the task as UNPAID
        task.status = 'UNPAID'
        task.save(update_fields=['status'])
        
        messages.info(request, f"Vazifa #{task.id} 'To'lanmagan' deb belgilandi.")
        return redirect(reverse('debtors_management') + '#unpaid')
        
    return redirect('debtors_management')


@login_required
@permission_required(['SUPERUSER'])
def task_check_view(request, task_id):
    task = get_object_or_404(
        Task.objects.select_related(
            'truck', 'truck__driver_profile', 'load', 'load__client', 'created_by'
        ), 
        id=task_id
    )
    
    # Handle manual truck details, which was missing
    if task.is_manual and task.manual_truck_id is not None:
        try:
            task.manual_truck_details = ManualTruck.objects.using('manual_trucks_db').get(id=task.manual_truck_id)
        except ManualTruck.DoesNotExist:
            task.manual_truck_details = None

    context = {'task': task}
    return render(request, 'dashboard/printable_check.html', context)


@login_required
@permission_required(['SUPERUSER'])
def settings_view(request):
    context = get_common_dashboard_context(request)
    company_settings, created = CompanySettings.objects.get_or_create(pk=1)

    if request.method == 'POST':
        profile_form = AdminUserUpdateForm(request.POST, request.FILES, instance=request.user)
        password_form = AdminPasswordChangeForm(user=request.user, data=request.POST)
        admin_user_form = AdminUserCreationForm(request.POST)
        superuser_form = SuperuserCreationForm(request.POST)
        company_settings_form = CompanySettingsForm(request.POST, instance=company_settings)

        if 'profile_update' in request.POST:
            if profile_form.is_valid():
                profile_form.save()
                messages.success(request, 'Profil muvaffaqiyatli yangilandi!')
            else:
                messages.error(request, 'Profilni yangilashda xatolik yuz berdi.')
        
        elif 'password_change' in request.POST:
            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Parol muvaffaqiyatli o\'zgartirildi!')
            else:
                messages.error(request, 'Parolni o\'zgartirishda xatolik yuz berdi.')
        
        elif 'create_user' in request.POST:
            if admin_user_form.is_valid():
                user = admin_user_form.save()
                messages.success(request, f'Foydalanuvchi "{user.username}" muvaffaqiyatli yaratildi!')
            else:
                messages.error(request, 'Foydalanuvchi yaratishda xatolik yuz berdi.')

        elif 'create_superuser' in request.POST:
            if superuser_form.is_valid():
                superuser = superuser_form.save()
                messages.success(request, f'Superfoydalanuvchi "{superuser.username}" muvaffaqiyatli yaratildi!')
            else:
                messages.error(request, 'Superfoydalanuvchi yaratishda xatolik yuz berdi.')
        
        elif 'company_settings_update' in request.POST:
            if company_settings_form.is_valid():
                company_settings_form.save()
                messages.success(request, 'Kompaniya sozlamalari muvaffaqiyatli yangilandi!')
            else:
                messages.error(request, 'Kompaniya sozlamalarini yangilashda xatolik yuz berdi.')

        return redirect('settings')

    else:
        profile_form = AdminUserUpdateForm(instance=request.user)
        password_form = AdminPasswordChangeForm(user=request.user)
        admin_user_form = AdminUserCreationForm()
        superuser_form = SuperuserCreationForm()
        company_settings_form = CompanySettingsForm(instance=company_settings)
    
    context['profile_form'] = profile_form
    context['password_form'] = password_form
    context['admin_user_form'] = admin_user_form
    context['superuser_form'] = superuser_form
    context['company_settings_form'] = company_settings_form
    context['company_settings'] = company_settings
    return render(request, 'dashboard/settings_content.html', context)


def logged_out_view(request):
    return render(request, 'logged_out.html')

from rest_framework.test import APIRequestFactory
from api.views import TaskViewSet

@login_required
@permission_required(['SUPERUSER', 'DISPATCHER'])
def unassign_task_view(request, task_id):
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id)
        
        driver_profile = task.truck.driver_profile if task.truck else None

        # Re-activate the associated load and restore its weight
        if task.load:
            # Use an atomic update to prevent race conditions
            load_to_update = Load.objects.filter(pk=task.load.pk)
            update_kwargs = {'is_active': True}
            
            if task.assigned_weight is not None and task.assigned_weight > 0:
                update_kwargs['remaining_weight'] = F('remaining_weight') + task.assigned_weight
            
            load_to_update.update(**update_kwargs)
        
        # Unassign the truck and set status back to PENDING
        task.truck = None
        task.status = 'PENDING'
        task.save()
        
        # --- Notify original driver that the task is removed ---
        if driver_profile:
            channel_layer = get_channel_layer()
            group_name = f'driver_notifications_{driver_profile.id}'
            # We need to refresh the task to serialize it correctly after changes
            task.refresh_from_db() 
            payload = AssignedTaskSerializer(task).data
            async_to_sync(channel_layer.group_send)(
                group_name,
                {
                    'type': 'load_unassigned',
                    'load': payload
                }
            )
        # --- End WebSocket Notification ---

        messages.success(request, f'Vazifa #{task.id} muvaffaqiyatli bekor qilindi va yuklar ro\'yxatiga qaytarildi.')
    return redirect('assigned_tasks_list')


@login_required
@permission_required(['SUPERUSER', 'DISPATCHER'])
def complete_task(request, task_id):
    if request.method == 'POST':
        task = get_object_or_404(Task, id=task_id)
        driver_profile = task.truck.driver_profile if task.truck else None

        task.status = 'COMPLETED'
        task.completed_at = timezone.now() # Set completed_at timestamp
        task.save()

        # --- Notify original driver that the task is removed from their active list ---
        if driver_profile:
            channel_layer = get_channel_layer()
            group_name = f'driver_notifications_{driver_profile.id}'
            payload = AssignedTaskSerializer(task).data
            async_to_sync(channel_layer.group_send)(
                group_name,
                {
                    'type': 'load_unassigned',
                    'load': payload
                }
            )
        # --- End WebSocket Notification ---

        messages.success(request, f'Vazifa #{task.id} muvaffaqiyatli yakunlandi.')
        return redirect('assigned_tasks_list')
    return redirect('assigned_tasks_list')


@login_required
@permission_required(['SUPERUSER'])
def salaries_list_view(request):
    context = get_common_dashboard_context(request)
    company_settings, created = CompanySettings.objects.get_or_create(pk=1)
    profit_percentage = company_settings.profit_percentage / Decimal('100')

    # Subquery to calculate the sum of shares owed to a dispatcher
    # This includes tasks where the company has been paid, but the dispatcher has not.
    unpaid_share_subquery = Task.objects.filter(
        created_by=models.OuterRef('pk'), 
        status='COMPLETED', 
        paid=True,
        dispatcher_paid=False
    ).values('created_by').annotate(
        total_unpaid=Sum(
            F('company_share') * (Decimal('1.0') - profit_percentage),
            output_field=models.DecimalField()
        )
    ).values('total_unpaid')

    # Annotate the dispatchers queryset with the calculated unpaid share
    dispatchers = AdminUser.objects.filter(role='DISPATCHER').annotate(
        total_unpaid_share=Coalesce(models.Subquery(unpaid_share_subquery, output_field=models.DecimalField()), Decimal('0.00'))
    ).order_by('full_name')

    search_query = request.GET.get('search', '')
    if search_query:
        dispatchers = dispatchers.filter(
            Q(full_name__icontains=search_query) |
            Q(phone_number__icontains=search_query)
        )

    context['dispatchers'] = dispatchers
    context['search_query'] = search_query
    return render(request, 'dashboard/salaries_list.html', context)


@login_required
@permission_required(['SUPERUSER'])
def salary_detail_view(request, pk):
    context = get_common_dashboard_context(request)
    dispatcher = get_object_or_404(AdminUser, pk=pk, role='DISPATCHER')

    end_date = timezone.now().date()
    start_date = end_date - timezone.timedelta(days=10) # Default to last 10 days
    
    if request.GET.get('start_date'):
        try:
            start_date = timezone.datetime.strptime(request.GET.get('start_date'), '%Y-%m-%d').date()
        except ValueError:
            pass
    if request.GET.get('end_date'):
        try:
            end_date = timezone.datetime.strptime(request.GET.get('end_date'), '%Y-%m-%d').date()
        except ValueError:
            pass

    # 1. Get tasks where company has been paid, within the date range
    eligible_tasks = Task.objects.filter(
        created_by=dispatcher, 
        status='COMPLETED',
        paid=True, # Company has been paid
        date__range=[start_date, end_date]
    ).order_by('-date', '-id')

    # 2. Calculate totals for display
    total_task_price = sum(task.price for task in eligible_tasks if task.price)
    total_company_revenue = sum(task.company_share for task in eligible_tasks if task.company_share)
    total_company_net_profit = sum(task.company_net_profit for task in eligible_tasks)

    # 3. Calculate what is owed to the dispatcher (eligible tasks that have not been paid to them)
    total_dispatcher_payout = Decimal('0.00')
    for task in eligible_tasks:
        if not task.dispatcher_paid:
            total_dispatcher_payout += task.dispatcher_share

    # 4. Determine if the payment button should be active
    can_mark_as_paid = total_dispatcher_payout > 0

    context.update({
        'dispatcher': dispatcher,
        'completed_tasks': eligible_tasks, # Pass all eligible tasks to template
        'start_date': start_date,
        'end_date': end_date,
        'total_task_price': total_task_price,
        'total_company_revenue': total_company_revenue,
        'total_dispatcher_payout': total_dispatcher_payout, # This is the amount to be paid
        'total_company_net_profit': total_company_net_profit,
        'can_mark_as_paid': can_mark_as_paid, # Use this in template
    })
    return render(request, 'dashboard/salary_detail.html', context)


@login_required
@permission_required(['SUPERUSER'])
def mark_salary_paid_view(request, pk):
    if request.method == 'POST':
        dispatcher = get_object_or_404(AdminUser, pk=pk, role='DISPATCHER')
        
        start_date_str = request.POST.get('start_date')
        end_date_str = request.POST.get('end_date')
        total_amount_str = request.POST.get('total_amount')

        try:
            start_date = timezone.datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = timezone.datetime.strptime(end_date_str, '%Y-%m-%d').date()
            total_amount = Decimal(total_amount_str)
        except (ValueError, TypeError):
            messages.error(request, "Noto'g'ri sana yoki summa formatlari.")
            return redirect('salary_detail', pk=pk)
        
        # Only proceed if there is an actual amount to pay
        if total_amount > 0:
            # Create a record of this payment for history
            SalaryPayment.objects.create(
                dispatcher=dispatcher,
                start_date=start_date,
                end_date=end_date,
                total_amount=total_amount,
                paid_by=request.user
            )

            # Mark the individual tasks as paid to the dispatcher
            Task.objects.filter(
                created_by=dispatcher,
                status='COMPLETED',
                paid=True, # Eligible tasks
                dispatcher_paid=False, # Unpaid to dispatcher
                date__range=[start_date, end_date]
            ).update(dispatcher_paid=True)

            messages.success(request, f"{dispatcher.full_name} uchun {total_amount:,.0f} so'm maosh ({start_date} - {end_date}) muvaffaqiyatli to'landi.")
        else:
            messages.warning(request, "To'lash uchun summa mavjud emas.")

        return redirect('salary_detail', pk=pk)
    return redirect('salaries_list')

@login_required
@permission_required(['SUPERUSER'])
def salary_payments_history_view(request):
    context = get_common_dashboard_context(request)
    payments = SalaryPayment.objects.select_related('dispatcher', 'paid_by').order_by('-paid_at')
    context['payments'] = payments
    return render(request, 'dashboard/salary_payments_history.html', context)


@login_required
@permission_required(['SUPERUSER'])
def manage_telegram_bot(request):
    """
    View to manage the Telegram bot settings.
    """
    bot_settings = TelegramBotSettings.load()
    if request.method == 'POST':
        form = TelegramBotSettingsForm(request.POST, instance=bot_settings)
        if form.is_valid():
            form.save()
            messages.success(request, 'Telegram bot sozlamalari muvaffaqiyatli yangilandi!')
            return redirect('manage_telegram_bot')
        else:
            messages.error(request, 'Ma\'lumotlarni saqlashda xatolik yuz berdi.')
    else:
        form = TelegramBotSettingsForm(instance=bot_settings)

    context = get_common_dashboard_context(request)
    context['form'] = form
    return render(request, 'dashboard/telegram_bot_management.html', context)