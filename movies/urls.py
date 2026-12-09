from django.urls import path
from . import views

app_name = 'movies'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('movie/<int:movie_id>/', views.movie_detail_view, name='movie_detail'),
    path('api/movies/', views.api_movies_list, name='api_movies'),
    path('api/movies/<int:movie_id>/react/', views.api_react_verdict, name='api_react'),
    path('api/movies/<int:movie_id>/reviews/', views.api_movie_reviews, name='api_reviews'),
    # Authentication endpoints
    path('api/auth/register/', views.api_auth_register, name='api_register'),
    path('api/auth/login/', views.api_auth_login, name='api_login'),
    path('api/auth/logout/', views.api_auth_logout, name='api_logout'),
    path('api/auth/status/', views.api_auth_status, name='api_auth_status'),
    path('logout/', views.logout_view, name='logout'),
]
