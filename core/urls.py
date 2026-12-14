from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

urlpatterns = [
    # Phase 2
    path('auth/register/', views.RegisterView.as_view()),
    path('auth/login/', views.LoginView.as_view()),
    path('auth/refresh/', TokenRefreshView.as_view()),
    path('auth/me/', views.MeView.as_view()),
    path('admin/dashboard/', views.AdminDashboardView.as_view()),
    path('healthpost/dashboard/', views.HealthPostDashboardView.as_view()),

    # Phase 3: stock
    path('public/stock/', views.PublicStockView.as_view()),
    path('admin/stock/', views.StockBatchListCreateView.as_view()),

    # Phase 3: requests
    path('healthpost/requests/', views.MyRequestListCreateView.as_view()),
    path('admin/requests/', views.AdminRequestListView.as_view()),
    path('admin/requests/<int:pk>/decision/', views.RequestDecisionView.as_view()),
]