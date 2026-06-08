from django.contrib import admin
from .models import Brand, Car, CarReview

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ['name', 'country']

@admin.register(Car)
class CarAdmin(admin.ModelAdmin):
    list_display = ['brand', 'model', 'year', 'price', 'discount', 'origin', 'is_sold']
    list_filter = ['brand', 'year', 'is_sold', 'origin']
    search_fields = ['brand__name', 'model']
    
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)

@admin.register(CarReview)
class CarReviewAdmin(admin.ModelAdmin):
    list_display = ['car', 'user', 'rating', 'status', 'created_at']
    list_filter = ['status', 'rating']
    search_fields = ['car__brand__name', 'car__model', 'user__username']