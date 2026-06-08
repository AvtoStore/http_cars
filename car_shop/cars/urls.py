from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # Главная и каталог
    path('', views.index, name='index'),
    path('catalog/', views.catalog, name='catalog'),
    path('car/<int:car_id>/', views.car_detail, name='car_detail'),
    
    # Авторизация пользователей
    path('auth/register/', views.register, name='register'),
    path('auth/login/', views.user_login, name='login'),
    path('auth/logout/', views.user_logout, name='logout'),
    
    # Новости
    path('news/', views.news_list, name='news_list'),
    path('news/<int:news_id>/', views.news_detail, name='news_detail'),
    path('news/<int:news_id>/like/', views.like_news, name='like_news'),
    path('news/<int:news_id>/comment/', views.add_comment, name='add_comment'),
    
    # Покупка
    path('buy/<int:car_id>/', views.buy_car, name='buy_car'),
    path('order/success/', views.order_success, name='order_success'),
    
    # Контакты и обратная связь
    path('about/', views.about, name='about'),
    path('feedback/submit/', views.feedback_submit, name='feedback_submit'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)