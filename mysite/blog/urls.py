from django.urls import path
from .views import register, login_view, post_listed, post_create, post_single, logout_view, index_view, post_edit, post_delete, post_search

urlpatterns = [
    path('register/', register, name='register'),
    path('login/', login_view, name='login'),
    path('posts/', post_listed, name='post_index'),
    path('posts/create', post_create, name='post_create'),
    path('post/<int:id>/', post_single, name='post_single'),
    path('logout/', logout_view, name='logout'),
    path('', index_view, name='index'),
    path('post/<int:id>/edit/', post_edit, name='post_edit'),
    path('post/<int:id>/delete', post_delete, name='post_delete'),
    path('search/', post_search, name='post_search')
]
