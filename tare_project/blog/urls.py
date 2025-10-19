from django.urls import path
from . import views
from .views_personal import PersonalHomeView

app_name = 'blog'

urlpatterns = [
    # 文章列表页
    path('', views.post_list, name='post_list'),
    # 文章详情页
    path('post/<int:year>/<int:month>/<int:day>/<slug:post>/', views.post_detail, name='post_detail'),
    # 分类页面
    path('category/<path:category>/', views.category_detail, name='category_detail'),
    # 标签页面
    path('tag/<path:tag>/', views.tag_detail, name='tag_detail'),
    # 文章点赞功能
    path('post/<int:post_id>/like/', views.post_like, name='post_like'),
    # 作者详情页 - 使用正确的参数名username
    path('author/<str:username>/', views.author_detail, name='author_detail'),
    # 搜索功能
    path('search/', views.post_search, name='post_search'),
    # 归档列表页面
    path('archives/', views.archives_list, name='archives_list'),
    # 归档页面
    path('archive/<int:year>/<int:month>/', views.post_archive, name='post_archive'),
    # 精选文章页面
    path('featured/', views.featured_posts, name='featured_posts'),
    # 个人主页
    path('personal/', PersonalHomeView.as_view(), name='personal_home'),
]