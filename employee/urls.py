"""
URL configuration for employeemanagment project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from employee import views
from django.contrib.auth import views as auth_views

urlpatterns = [

    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('employee-dashboard/', views.employee_dashboard_view, name='employee_dashboard'),
    path('add/', views.add_employee, name='add_employee'),
    path('employee/', views.employee, name='employee'),
    path('change-password/', views.change_password, name='change_password'),
    path("process-salary/", views.process_salary, name="process_salary"),
    path("generate-payroll/", views.generate_payroll, name="generate_payroll"),
    path("payroll-list/", views.payroll_list, name="payroll_list"),
    path("payroll/status/<int:pk>/", views.toggle_payroll_status, name="toggle_payroll_status"),
    path('delete/<int:pk>/', views.delete_employee, name='delete_employee'),
    path("my-salary/", views.salary_details, name="salary_details"),
    path("salary-details/", views.salary_details, name="salary_details"),
    path("salary-slip/<int:salary_id>/", views.download_salary_slip, name="download_salary_slip"),
    path('leave/', views.leave_request, name='leave_request'),
    path("take-attendance/", views.take_attendance, name="take_attendance"),
    path("attendance-report/", views.attendance_report, name="attendance_report"),
    path("my-attendance/", views.employee_attendance, name="employee_attendance"),
    path("attendance-export/", views.export_attendance_csv, name="export_attendance_csv"),
    path('leavelist/', views.leave_list, name='leave_list'),
    path('register/', views.register_view, name='register'),
    path('leave-status/', views.leave_status, name='leave_status'),
    path('update/<int:pk>/', views.update_employee, name='update_employee'),
    path('profile/', views.profile_view, name='profile'),
    path('predict-salary/', views.predict_salary, name='predict_salary'),
    path('predict_leave/', views.predict_leave, name='predict_leave'),
    path('leavelist/<int:leave_id>/approve/', views.approve_leave, name='approve_leave'),
    path('leavelist/<int:leave_id>/reject/', views.reject_leave, name='reject_leave'),
]