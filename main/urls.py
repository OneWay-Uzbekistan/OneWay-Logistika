from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    
    # Digital and Manual Trucks
    path('trucks/digital/', views.trucks_list, name='trucks_list'),
    path('trucks/manual/', views.manual_trucks_list, name='manual_trucks_list'),
    path('trucks/manual/add/', views.manual_truck_create, name='manual_truck_create'),
    path('trucks/manual/<int:pk>/edit/', views.edit_manual_truck, name='edit_manual_truck'),
    path('trucks/manual/<int:pk>/delete/', views.delete_manual_truck, name='delete_manual_truck'),

    path('drivers/', views.drivers_list, name='drivers_list'),

    path('truck/add/', views.add_truck, name='add_truck'),
    path('truck/<int:truck_id>/edit/', views.edit_truck, name='edit_truck'),
    path('truck/<int:pk>/delete/', views.delete_truck, name='delete_truck'), # New URL for deleting digital trucks
    path('load/<int:pk>/delete/', views.delete_load, name='delete_load'), # New URL for deleting loads
    path('driver/<int:driver_id>/block/', views.block_driver, name='block_driver'),
    path('driver/<int:driver_id>/unblock/', views.unblock_driver, name='unblock_driver'),
    path('driver/<int:driver_id>/delete/', views.delete_driver, name='delete_driver'), # New URL for deleting DriverProfile
    path('workers/<int:pk>/activate/', views.activate_worker, name='activate_worker'), # New URL for activating workers
    path('map/', views.map_view, name='map_view'),
    path('shippers/', views.shippers_list, name='shippers_list'),
    path('assigned-tasks/', views.assigned_tasks_list, name='assigned_tasks_list'),
    path('shippers/assign_truck/', views.assign_truck, name='assign_truck'),
    path('reports/', views.reports_view, name='reports_view'),
    path('debtors/', views.debtors_management_view, name='debtors_management'),
    path('history/', views.history_list_view, name='history_list'),
    path('workers/', views.workers_list, name='workers_list'),
    path('workers/<int:pk>/edit/', views.edit_worker, name='edit_worker'),
    path('workers/<int:pk>/delete/', views.delete_worker, name='delete_worker'),
    path('salaries/', views.salaries_list_view, name='salaries_list'),
    path('salaries/<int:pk>/', views.salary_detail_view, name='salary_detail'),
    path('salaries/<int:pk>/mark-paid/', views.mark_salary_paid_view, name='mark_salary_paid'),
    path('salaries/history/', views.salary_payments_history_view, name='salary_payments_history'),
    path('manage-landing-page/', views.manage_landing_page, name='manage_landing_page'),
    path('settings/', views.settings_view, name='settings'),
    path('logged-out/', views.logged_out_view, name='logged_out'),
    path('tasks/<int:task_id>/unassign/', views.unassign_task_view, name='unassign_task'),
    path('tasks/<int:task_id>/complete/', views.complete_task, name='complete_task'),
    path('task/<int:task_id>/mark-paid/', views.mark_task_as_paid_view, name='mark_task_as_paid'),
    path('task/<int:task_id>/mark-unpaid/', views.mark_task_as_unpaid_view, name='mark_task_as_unpaid'),
    path('task/<int:task_id>/print/', views.task_check_view, name='task_check_print'),
    path('telegram-bot/', views.manage_telegram_bot, name='manage_telegram_bot'),
]