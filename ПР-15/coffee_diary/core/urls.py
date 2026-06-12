from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CoffeeEntryViewSet, RegisterView

router = DefaultRouter()
router.register(r'coffee-entries', CoffeeEntryViewSet, basename='coffee-entry')

urlpatterns = [
    path('', include(router.urls)),
    path('auth/register/', RegisterView.as_view(), name='register'),
]
