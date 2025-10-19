from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.views.generic import ListView
from django.db.models import Count, Q
from django.contrib.auth.models import User
from django.utils import timezone
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Post, Category, Tag, Comment
from .forms import CommentForm


def get_sidebar_context():
    """获取侧边栏所需的数据"""
    # 获取所有分类及其文章数量
    categories = Category.objects.annotate(post_count=Count('posts')).order_by('-post_count')
    
    # 获取所有标签及其文章数量
    tags = Tag.objects.annotate(post_count=Count('posts')).order_by('-post_count')[:20]  # 只显示20个标签
    
    # 获取热门文章（根据浏览量排序）
    popular_posts = Post.objects.filter(status='published').order_by('-views')[:5]
    
    # 获取精选文章
    featured_posts = Post.objects.filter(status='published', is_featured=True).order_by('-published_date')[:3]
    
    return {
        'categories': categories,
        'tags': tags,
        'popular_posts': popular_posts,
        'featured_posts': featured_posts,
    }


def post_list(request):
    """博客首页，展示已发布的文章列表"""
    # 先获取置顶文章
    sticky_posts = Post.objects.filter(status='published', is_sticky=True).order_by('-published_date')
    # 然后获取普通文章，排除置顶文章
    normal_posts = Post.objects.filter(status='published', is_sticky=False).order_by('-published_date')
    
    # 合并置顶文章和普通文章
    posts = list(sticky_posts) + list(normal_posts)
    
    # 分页
    paginator = Paginator(posts, 10)  # 每页显示10篇文章
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        # 如果page不是整数，返回第一页
        posts = paginator.page(1)
    except EmptyPage:
        # 如果page超出范围，返回最后一页
        posts = paginator.page(paginator.num_pages)
    
    # 获取侧边栏数据
    context = get_sidebar_context()
    context.update({
        'posts': posts,
        'page': page,
    })
    return render(request, 'blog/post_list.html', context)


def post_detail(request, year, month, day, post):
    """文章详情页"""
    post = get_object_or_404(Post, slug=post,
                           status='published',
                           published_date__year=year,
                           published_date__month=month,
                           published_date__day=day)
    
    # 使用自定义方法增加浏览量
    post.increment_views()
    
    # 获取文章评论（只获取顶级评论，回复会在模板中处理）
    comments = post.comments.filter(is_approved=True, parent__isnull=True).order_by('created_at')
    
    # 获取上一篇和下一篇文章
    previous_post = Post.objects.filter(status='published', published_date__lt=post.published_date).order_by('-published_date').first()
    next_post = Post.objects.filter(status='published', published_date__gt=post.published_date).order_by('published_date').first()
    
    # 处理评论表单
    comment_form = CommentForm()
    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.post = post
            
            # 检查是否是回复评论
            parent_id = request.POST.get('parent_id')
            if parent_id and parent_id.isdigit():
                try:
                    parent_comment = Comment.objects.get(id=parent_id, post=post)
                    comment.parent = parent_comment
                except Comment.DoesNotExist:
                    messages.error(request, '回复的评论不存在')
                    return redirect('blog:post_detail', year=year, month=month, day=day, post=post.slug)
            
            comment.save()
            messages.success(request, '评论已提交，等待审核！')
            return redirect('blog:post_detail', year=year, month=month, day=day, post=post.slug)
    
    # 获取侧边栏数据
    context = get_sidebar_context()
    context.update({
        'post': post,
        'comments': comments,
        'previous_post': previous_post,
        'next_post': next_post,
        'comment_form': comment_form,
    })
    return render(request, 'blog/post_detail.html', context)


@require_POST
def post_like(request, post_id):
    """文章点赞功能"""
    post = get_object_or_404(Post, id=post_id, status='published')
    
    # 增加点赞数
    post.likes += 1
    post.save()
    
    return JsonResponse({'status': 'success', 'message': '点赞成功', 'likes': post.likes})


def category_detail(request, category):
    """分类页面"""
    category = get_object_or_404(Category, slug=category)
    posts = category.posts.filter(status='published').order_by('-published_date')
    
    # 分页
    paginator = Paginator(posts, 10)
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    # 获取侧边栏数据
    context = get_sidebar_context()
    context.update({
        'category': category,
        'posts': posts,
    })
    return render(request, 'blog/category_detail.html', context)


def tag_detail(request, tag):
    """标签页面"""
    tag = get_object_or_404(Tag, slug=tag)
    posts = tag.posts.filter(status='published').order_by('-published_date')
    
    # 分页
    paginator = Paginator(posts, 10)
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    # 获取侧边栏数据
    context = get_sidebar_context()
    context.update({
        'tag': tag,
        'posts': posts,
    })
    return render(request, 'blog/tag_detail.html', context)


def author_detail(request, username):
    """作者页面"""
    author = get_object_or_404(User, username=username)
    posts = author.blog_posts.filter(status='published').order_by('-published_date')
    
    # 分页
    paginator = Paginator(posts, 10)
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    # 获取侧边栏数据
    context = get_sidebar_context()
    context.update({
        'author': author,
        'posts': posts,
    })
    return render(request, 'blog/author_detail.html', context)


def post_search(request):
    """搜索页面"""
    query = request.GET.get('q')
    if query:
        posts = Post.objects.filter(status='published').filter(
            Q(title__icontains=query) | 
            Q(content__icontains=query) | 
            Q(excerpt__icontains=query) |
            Q(tags__name__icontains=query)
        ).distinct().order_by('-published_date')
    else:
        posts = Post.objects.none()
    
    # 分页
    paginator = Paginator(posts, 10)
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    # 获取侧边栏数据
    context = get_sidebar_context()
    context.update({
        'query': query,
        'posts': posts,
    })
    return render(request, 'blog/post_search.html', context)


def post_archive(request, year, month):
    """文章归档页面"""
    posts = Post.objects.filter(status='published',
                               published_date__year=year,
                               published_date__month=month).order_by('-published_date')
    
    # 分页
    paginator = Paginator(posts, 10)
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    # 获取侧边栏数据
    context = get_sidebar_context()
    context.update({
        'posts': posts,
        'year': year,
        'month': month,
    })
    return render(request, 'blog/post_archive.html', context)


def archives_list(request):
    """归档列表页面"""
    # 获取所有已发布文章的年份和月份，并统计每段时间的文章数量
    archives = Post.objects.filter(status='published').dates('published_date', 'month', order='DESC')
    
    # 转换为包含文章数量的列表
    archive_data = []
    for archive in archives:
        post_count = Post.objects.filter(
            status='published',
            published_date__year=archive.year,
            published_date__month=archive.month
        ).count()
        archive_data.append({
            'year': archive.year,
            'month': archive.month,
            'post_count': post_count
        })
    
    # 获取侧边栏数据
    context = get_sidebar_context()
    context.update({
        'archives': archive_data,
    })
    return render(request, 'blog/archives_list.html', context)

def featured_posts(request):
    """精选文章页面"""
    posts = Post.objects.filter(status='published', is_featured=True).order_by('-published_date')
    
    # 分页
    paginator = Paginator(posts, 10)
    page = request.GET.get('page')
    try:
        posts = paginator.page(page)
    except PageNotAnInteger:
        posts = paginator.page(1)
    except EmptyPage:
        posts = paginator.page(paginator.num_pages)
    
    # 获取侧边栏数据
    context = get_sidebar_context()
    context.update({
        'posts': posts,
    })
    return render(request, 'blog/featured_posts.html', context)
