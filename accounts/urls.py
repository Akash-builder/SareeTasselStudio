
from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.customer_login, name='login'),
    path('logout/', views.customer_logout, name='logout'),
    path('dashboard/', views.customer_dashboard, name='customer_dashboard'),
    path('customer_profile/', views.customer_profile, name='customer_profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('change-password/', views.change_password, name='change_password'),
    path('profile/remove-picture/', views.remove_profile_picture, name='remove_profile_picture'),
]
