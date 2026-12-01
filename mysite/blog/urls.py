from django.urls import path
from .views import register, login_view, post_listed, post_create

urlpatterns = [
    path('register/', register, name='register'),
    path('login/', login_view, name='login'),
    path('posts/', post_listed, name='post_index'),
    path('posts/create', post_create, name='post_create')
]
