from django.urls import path
from . import admin_views

urlpatterns = [
    # Админ-панель
    path('admin/login/', admin_views.admin_login, name='admin_login'),
    path('admin/logout/', admin_views.admin_logout, name='admin_logout'),
    path('admin/', admin_views.admin_dashboard, name='admin_dashboard'),
    path('admin/orders/', admin_views.admin_orders, name='admin_orders'),
    path('admin/orders/<int:order_id>/update/', admin_views.admin_order_update, name='admin_order_update'),
    path('admin/cars/', admin_views.admin_cars, name='admin_cars'),
    path('admin/cars/add/', admin_views.admin_car_add, name='admin_car_add'),
    path('admin/cars/<int:car_id>/edit/', admin_views.admin_car_edit, name='admin_car_edit'),
    path('admin/cars/<int:car_id>/delete/', admin_views.admin_car_delete, name='admin_car_delete'),
    path('admin/brands/', admin_views.admin_brands, name='admin_brands'),
    path('admin/brands/add/', admin_views.admin_brand_add, name='admin_brand_add'),
    path('admin/brands/<int:brand_id>/edit/', admin_views.admin_brand_edit, name='admin_brand_edit'),
    path('admin/brands/<int:brand_id>/delete/', admin_views.admin_brand_delete, name='admin_brand_delete'),
    path('admin/promotions/', admin_views.admin_promotions, name='admin_promotions'),
    path('admin/promotions/add/', admin_views.admin_promotion_add, name='admin_promotion_add'),
    path('admin/promotions/<int:promotion_id>/edit/', admin_views.admin_promotion_edit, name='admin_promotion_edit'),
    path('admin/promotions/<int:promotion_id>/delete/', admin_views.admin_promotion_delete, name='admin_promotion_delete'),
    path('admin/news/', admin_views.admin_news, name='admin_news'),
    path('admin/news/add/', admin_views.admin_news_add, name='admin_news_add'),
    path('admin/news/<int:news_id>/edit/', admin_views.admin_news_edit, name='admin_news_edit'),
    path('admin/news/<int:news_id>/delete/', admin_views.admin_news_delete, name='admin_news_delete'),
    path('admin/reviews/', admin_views.admin_reviews, name='admin_reviews'),
    path('admin/reviews/<int:review_id>/update/', admin_views.admin_review_update, name='admin_review_update'),
    path('admin/feedback/', admin_views.admin_feedback, name='admin_feedback'),
    path('admin/feedback/<int:feedback_id>/update/', admin_views.admin_feedback_update, name='admin_feedback_update'),
]