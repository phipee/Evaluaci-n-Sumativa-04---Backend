from django.urls import path
from rest_framework.permissions import AllowAny
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import CategoriaViewSet, MeView, PedidoViewSet, ProductoViewSet

router = DefaultRouter()
router.register('categorias', CategoriaViewSet, basename='categoria')
router.register('productos', ProductoViewSet, basename='producto')
router.register('pedidos', PedidoViewSet, basename='pedido')

urlpatterns = [
    path(
        'auth/login/',
        TokenObtainPairView.as_view(permission_classes=[AllowAny]),
        name='token_obtain_pair',
    ),
    path(
        'auth/refresh/',
        TokenRefreshView.as_view(permission_classes=[AllowAny]),
        name='token_refresh',
    ),
    path('me/', MeView.as_view(), name='me'),
] + router.urls
