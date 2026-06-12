from rest_framework import viewsets, status, generics
from rest_framework.authtoken.models import Token
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, extend_schema_view, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
from django.db.models import Avg, Count, Max, Min
from .models import CoffeeEntry
from .serializers import CoffeeEntryListSerializer, CoffeeEntryDetailSerializer, RegisterSerializer
from .permissions import IsOwner


class RegisterView(generics.CreateAPIView):
    """POST /api/auth/register/ — регистрация, возвращает токен."""
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            'message': f'Пользователь {user.username} успешно создан',
            'token': token.key,
            'user_id': user.id,
            'username': user.username,
        }, status=status.HTTP_201_CREATED)


@extend_schema_view(
    list=extend_schema(
        summary='Список записей кофейного дневника',
        parameters=[
            OpenApiParameter('coffee_type', OpenApiTypes.STR, OpenApiParameter.QUERY,
                             description='Фильтр по типу кофе', required=False),
            OpenApiParameter('favorite', OpenApiTypes.BOOL, OpenApiParameter.QUERY,
                             description='Только избранные (?favorite=true)', required=False),
        ],
    ),
    create=extend_schema(summary='Создать запись'),
    retrieve=extend_schema(summary='Получить запись по ID'),
    update=extend_schema(summary='Полное обновление записи'),
    partial_update=extend_schema(summary='Частичное обновление записи'),
    destroy=extend_schema(summary='Удалить запись'),
)
class CoffeeEntryViewSet(viewsets.ModelViewSet):
    """CRUD для записей кофейного дневника. Каждый пользователь видит только свои записи."""
    permission_classes = [IsAuthenticated, IsOwner]

    def get_queryset(self):
        qs = CoffeeEntry.objects.filter(owner=self.request.user)
        coffee_type = self.request.query_params.get('coffee_type')
        if coffee_type:
            qs = qs.filter(coffee_type=coffee_type)
        favorite = self.request.query_params.get('favorite')
        if favorite is not None:
            qs = qs.filter(favorite=(favorite.lower() == 'true'))
        return qs

    def get_serializer_class(self):
        if self.action == 'list':
            return CoffeeEntryListSerializer
        return CoffeeEntryDetailSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @extend_schema(summary='Статистика кофейного дневника')
    @action(detail=False, methods=['get'], url_path='stats')
    def stats(self, request):
        """GET /api/coffee-entries/stats/ — агрегированная статистика."""
        qs = self.get_queryset()
        if not qs.exists():
            return Response({'total_entries': 0,
                             'message': 'У вас пока нет записей!'})
        agg = qs.aggregate(avg_rating=Avg('rating'), max_rating=Max('rating'),
                           min_rating=Min('rating'), avg_caffeine=Avg('caffeine_level'))
        by_type = list(
            qs.values('coffee_type')
            .annotate(count=Count('id'), avg_rating=Avg('rating'))
            .order_by('-count')
        )
        type_display = dict(CoffeeEntry.COFFEE_TYPE_CHOICES)
        for item in by_type:
            item['coffee_type_display'] = type_display.get(item['coffee_type'], '')
            item['avg_rating'] = round(item['avg_rating'], 2)
        return Response({
            'total_entries': qs.count(),
            'favorite_count': qs.filter(favorite=True).count(),
            'average_rating': round(agg['avg_rating'] or 0, 2),
            'max_rating': agg['max_rating'],
            'min_rating': agg['min_rating'],
            'avg_caffeine_level': round(agg['avg_caffeine'] or 0, 2),
            'top_coffee_type': by_type[0]['coffee_type_display'] if by_type else None,
            'by_coffee_type': by_type,
        })
