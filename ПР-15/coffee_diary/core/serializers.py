from rest_framework import serializers
from django.contrib.auth.models import User
from .models import CoffeeEntry


class CoffeeEntryListSerializer(serializers.ModelSerializer):
    """Краткое представление для GET /coffee-entries/"""
    owner_username = serializers.CharField(source='owner.username', read_only=True)
    coffee_type_display = serializers.CharField(source='get_coffee_type_display', read_only=True)

    class Meta:
        model = CoffeeEntry
        fields = ['id', 'coffee_name', 'coffee_type', 'coffee_type_display',
                  'rating', 'favorite', 'created_at', 'owner_username']
        read_only_fields = ['id', 'created_at', 'owner_username', 'coffee_type_display']


class CoffeeEntryDetailSerializer(serializers.ModelSerializer):
    """Полное представление для POST, PUT, PATCH, GET /coffee-entries/<id>/"""
    owner_username = serializers.CharField(source='owner.username', read_only=True)
    coffee_type_display = serializers.CharField(source='get_coffee_type_display', read_only=True)

    class Meta:
        model = CoffeeEntry
        fields = '__all__'
        read_only_fields = ['id', 'owner', 'created_at', 'owner_username', 'coffee_type_display']

    def validate_rating(self, value):
        if not (1 <= value <= 10):
            raise serializers.ValidationError('Оценка должна быть от 1 до 10.')
        return value

    def validate_caffeine_level(self, value):
        if not (1 <= value <= 5):
            raise serializers.ValidationError('Уровень кофеина должен быть от 1 до 5.')
        return value

    def validate_coffee_name(self, value):
        if not value.strip():
            raise serializers.ValidationError('Название кофе не может быть пустым.')
        return value.strip()


class RegisterSerializer(serializers.ModelSerializer):
    """Регистрация нового пользователя."""
    password = serializers.CharField(write_only=True, min_length=8,
                                     style={'input_type': 'password'})
    password2 = serializers.CharField(write_only=True,
                                      style={'input_type': 'password'},
                                      label='Подтверждение пароля')

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2']

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password': 'Пароли не совпадают.'})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        return User.objects.create_user(**validated_data)
