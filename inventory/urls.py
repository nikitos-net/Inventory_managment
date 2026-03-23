from django.urls import path, include
from . import views
from rest_framework.routers import DefaultRouter
from .api_views import ProductViewSet, InventoryViewSet, InventoryMovementViewSet

router = DefaultRouter()
router.register(r'products', ProductViewSet, basename='api-products')
router.register(r'inventory', InventoryViewSet, basename='api-inventory')
router.register(r'movements', InventoryMovementViewSet, basename='api-movements')

urlpatterns = [
    path('', views.index, name='index'),
    path('new/', views.add_inventory, name='add_inventory'),
    path('new/product/', views.create_product, name='create_product'),
    path('<int:pk>/', views.product, name='product'),
    path('<int:pk>/delete/', views.ProductDeleteView.as_view(), name='delete_product'),
    path('<int:pk>/update/', views.ProductUpdateView.as_view(), name='update_product'),
    path('login/', views.user_login, name = 'login'),
    path('signup/', views.user_signup, name = 'signup'),
    path('home/', views.home, name='home'),
    path('home/edit', views.UserProfileUpdate.as_view(), name='edit_profile'),
    path('logout/', views.user_logout, name='logout'),
    path('movements/', views.movements, name='movements'),
    path('movements/unprocessed', views.unprocessed_movements, name='unprocessed_movements'),
    path('movements/create', views.InventoryMovementCreateView.as_view(), name='movements_create'),
    path('movements/<int:pk>/apply/', views.ApplyMovementView.as_view(), name='apply_movement'),
    path('movements/my/', views.my_movements, name='my_movements'),
    path('support/create/', views.CreateSupportRequestView.as_view(), name='create_support'),
    path('support/my-requests/', views.MySupportRequestsView.as_view(), name='my_requests'),
    path('support/all-requests/', views.AllSupportRequestsView.as_view(), name='all_requests'),
    path('support/respond/<int:pk>/', views.RespondToRequestView.as_view(), name='respond_request'),
    path('api/v1/', include(router.urls)),
]
