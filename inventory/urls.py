from django.urls import path
from . import views

urlpatterns = [
    # Login / Logout
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Materials
    path('materials/', views.material_list, name='material_list'),
    path('materials/add/', views.material_add, name='material_add'),
    path('materials/<int:pk>/', views.material_detail, name='material_detail'),
    path('materials/<int:pk>/edit/', views.material_edit, name='material_edit'),

    # Stock IN/OUT
    path('stock/', views.stock_entry, name='stock_entry'),

    # Suppliers
    path('suppliers/', views.supplier_list, name='supplier_list'),

    # Reports
    path('reports/', views.reports, name='reports'),
    path('export-stock-report/', views.export_stock_report, name='export_stock_report'),
]