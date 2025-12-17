# operations/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from django.contrib.auth.views import LogoutView
from . import views

router = DefaultRouter()
router.register(r'operations', views.FinancialOperationViewSet)

# Web界面URL配置
urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(next_page='/'), name='logout'),
    path('operations/', views.FinancialOperationListView.as_view(), name='operation_list'),
    path('operations/<int:pk>/', views.FinancialOperationDetailView.as_view(), name='operation_detail'),
    path('operations/create/', views.FinancialOperationCreateView.as_view(), name='operation_create'),
    path('operations/<int:pk>/update/', views.FinancialOperationUpdateView.as_view(), name='operation_update'),
    path('operations/<int:pk>/delete/', views.FinancialOperationDeleteView.as_view(), name='operation_delete'),
    path('api/', include(router.urls)),  # API路径
]