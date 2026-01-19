from django.urls import path
from . import views
from .auth import ProfileView, ProfileEditView, RegistrationView
from .views import (
    PostCreateView, PostUpdateView, PostDeleteView,
    CommentUpdateView, CommentDeleteView
)

app_name = 'blog'

urlpatterns = [
    path('', views.index, name='index'),
    path('posts/<int:post_id>/', views.post_detail, name='post_detail'),
    path('category/<slug:category_slug>/', views.category_posts, name='category_posts'),
    path('profile/<str:username>/', ProfileView.as_view(), name='profile'),
    path('edit_profile/', ProfileEditView.as_view(), name='edit_profile'),
    path('auth/registration/', RegistrationView.as_view(), name='registration'),
    
    # Посты
    path('posts/create/', PostCreateView.as_view(), name='create_post'),
    path('posts/<int:post_id>/edit/', PostUpdateView.as_view(), name='edit_post'),
    path('posts/<int:post_id>/delete/', PostDeleteView.as_view(), name='delete_post'),
    
    # Комментарии
    path('posts/<int:post_id>/comment/', views.add_comment, name='add_comment'),
    path(
        'posts/<int:post_id>/edit_comment/<int:comment_id>/',
        CommentUpdateView.as_view(),
        name='edit_comment'
    ),
    path(
        'posts/<int:post_id>/delete_comment/<int:comment_id>/',
        CommentDeleteView.as_view(),
        name='delete_comment'
    ),
]