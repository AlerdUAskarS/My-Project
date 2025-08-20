from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register_user/', views.register_user, name='register_user'),
    path('register_admin/', views.register_admin, name='register_admin'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('add-product/', views.add_product, name='add_product'),
    path('delete-product/', views.delete_product, name='delete_product'),
    path('product-detail/', views.product_detail, name='product_detail'),
    path('add_to_basket/', views.add_to_basket, name='basket'),
]