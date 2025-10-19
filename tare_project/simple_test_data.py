#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
简化版测试数据生成脚本
使用显式配置的方式初始化Django
"""
import os
import sys
import django
import random
import datetime

# 获取项目根目录
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 显式配置Django设置
from django.conf import settings
if not settings.configured:
    settings.configure(
        DEBUG=True,
        INSTALLED_APPS=[
            'django.contrib.auth',
            'django.contrib.contenttypes',
            'django.contrib.sessions',
            'django.contrib.messages',
            'django.contrib.staticfiles',
            'blog',  # 添加你的blog应用
        ],
        DATABASES={
            'default': {
                'ENGINE': 'django.db.backends.sqlite3',
                'NAME': os.path.join(os.path.dirname(os.path.abspath(__file__)), 'db.sqlite3'),
            }
        },
        SECRET_KEY='test-secret-key',
        USE_TZ=True,
    )
    # 初始化Django
django.setup()

# 导入模型必须在Django设置配置后
from django.contrib.auth.models import User
from blog.models import Post, Category, Tag, Comment, SEOConfig

def main():
    print('开始生成基础测试数据...')
    
    # 创建超级用户
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123'
        )
        print('✅ 超级用户创建成功: admin/admin123')
    else:
        print('⚠️  超级用户已存在')
    
    # 创建一个普通作者
    if not User.objects.filter(username='author1').exists():
        author = User.objects.create_user(
            username='author1',
            email='author1@example.com',
            password='password123'
        )
        author.first_name = '张三'
        author.save()
        print('✅ 作者创建成功: author1')
    else:
        author = User.objects.get(username='author1')
    
    # 创建一个分类
    category, created = Category.objects.get_or_create(
        name='技术',
        defaults={
            'slug': 'tech',
            'description': '技术相关文章分类'
        }
    )
    if created:
        print('✅ 分类创建成功: 技术')
    
    # 创建几个标签
    tags_data = ['Python', 'Django', 'Web开发']
    for tag_name in tags_data:
        tag, created = Tag.objects.get_or_create(
            name=tag_name,
            defaults={'slug': tag_name.lower().replace(' ', '-')}
        )
        if created:
            print(f'✅ 标签创建成功: {tag_name}')
    
    # 获取标签用于关联文章
    tags = Tag.objects.all()
    
    # 创建一篇测试文章
    if Post.objects.count() == 0:
        post = Post.objects.create(
            title='Django博客系统测试文章',
            slug='django-test-post',
            author=author,
            category=category,
            content='这是一篇测试文章的内容。\n\n这是文章的第二段内容。',
            excerpt='这是文章摘要...',
            status='published',
            published_date=datetime.datetime.now() - datetime.timedelta(days=5),
            views=100,
            likes=10,
            meta_title='测试文章标题',
            meta_description='测试文章描述',
            meta_keywords='django,测试,博客',
            is_featured=True,
            is_sticky=False
        )
        post.tags.set(tags[:2])  # 关联前两个标签
        print('✅ 测试文章创建成功')
    
    # 创建一条评论
    post = Post.objects.first()
    if post and Comment.objects.count() == 0:
        Comment.objects.create(
            post=post,
            name='测试用户',
            email='test@example.com',
            content='这是一条测试评论！',
            is_approved=True,
            created_at=datetime.datetime.now() - datetime.timedelta(days=2)
        )
        print('✅ 测试评论创建成功')
    
    # 创建/更新SEO配置，使用正确的字段名称和get_solo方法
    seo_config = SEOConfig.get_solo()
    seo_config.site_name = '测试博客平台'
    seo_config.site_description = '这是一个Django博客测试平台'
    seo_config.default_keywords = 'django,博客,测试'
    seo_config.author = '测试作者'
    seo_config.google_analytics = ''
    seo_config.baidu_tongji = ''
    seo_config.save()
    print('✅ SEO配置创建/更新成功')
    
    print('\n基础测试数据生成完成！')
    print(f'统计信息:')
    print(f'- 用户: {User.objects.count()}')
    print(f'- 分类: {Category.objects.count()}')
    print(f'- 标签: {Tag.objects.count()}')
    print(f'- 文章: {Post.objects.count()}')
    print(f'- 评论: {Comment.objects.count()}')

if __name__ == '__main__':
    main()