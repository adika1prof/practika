from django.contrib import admin
from .models import CoffeeEntry


@admin.register(CoffeeEntry)
class CoffeeEntryAdmin(admin.ModelAdmin):
    list_display = ['id', 'owner', 'coffee_name', 'coffee_type', 'rating', 'favorite', 'created_at']
    list_filter = ['coffee_type', 'favorite', 'rating']
    search_fields = ['coffee_name', 'owner__username']
    readonly_fields = ['created_at']
