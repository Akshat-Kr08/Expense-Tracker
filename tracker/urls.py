from django.urls import path
from tracker import views

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('add-income/', views.add_income_view, name='add_income'),
    path('add-expense/', views.add_expense_view, name='add_expense'),
    path('view-income/', views.view_income_view, name='view_income'),
    path('view-expense/', views.view_expense_view, name='view_expense'),
    path('delete-income/<int:pk>/', views.delete_income_view, name='delete_income'),
    path('delete-expense/<int:pk>/', views.delete_expense_view, name='delete_expense'),
    path('export-income/', views.export_income_view, name='export_income'),
    path('export-expense/', views.export_expense_view, name='export_expense'),
    path('delete-account/', views.delete_account_view, name='delete_account'),
]