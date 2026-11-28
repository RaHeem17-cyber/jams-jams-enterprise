
from django.urls import path
from . import views

urlpatterns = [
    # Dashboard overview
    path('', views.dashboard_home, name='dashboard_home'),

    # Services
    path('services/', views.service_management, name='dashboard_service_list'),
    path('services/add/', views.service_create, name='dashboard_service_create'),
    path('services/<int:pk>/edit/', views.service_update, name='dashboard_service_update'),
    path('services/<int:pk>/delete/', views.service_delete, name='dashboard_service_delete'),

    # Projects
    path('projects/', views.project_management, name='dashboard_project_list'),
    path('projects/add/', views.project_create, name='dashboard_project_create'),
    path('projects/<int:pk>/edit/', views.project_update, name='dashboard_project_update'),
    path('projects/<int:pk>/delete/', views.project_delete, name='dashboard_project_delete'),

    # Inquiries
    path('inquiries/', views.inquiry_management, name='dashboard_inquiry_list'),
    path('inquiries/<int:inquiry_id>/',views.inquiry_detail,name='dashboard_inquiry_detail'),

    # Quotations
    path('quotations/', views.quotation_management, name='dashboard_quotation_list'),
    path('quotations/add/<int:inquiry_id>/', views.quotation_create, name='dashboard_quotation_create'),
    path('quotations/<int:quotation_id>/edit/', views.quotation_update, name='dashboard_quotation_update'),
    path('quotations/<int:quotation_id>/delete/', views.quotation_delete, name='dashboard_quotation_delete'),

    # Staff
    path('staff/', views.staff_management, name='dashboard_staff_list'),
    path('staff/add/', views.staff_create, name='dashboard_staff_create'),
    path('staff/<int:pk>/edit/', views.staff_update, name='dashboard_staff_update'),

    # Reports
    path('reports/', views.reports_page, name='dashboard_reports'),
    path('reports/export/excel/', views.export_excel_report, name='export_excel_report'),
    path('reports/export/pdf/', views.export_pdf_report, name='export_pdf_report'),
    path('reports/export/csv/', views.export_csv_report, name='export_csv_report'),
]
