#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
博客系统测试数据生成脚本
用于生成测试用的文章、分类、标签和评论数据
"""
import os
import django
import random
import datetime
from django.contrib.auth.models import User

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tare_project.settings')
django.setup()

from blog.models import Post, Category, Tag, Comment, SEOConfig

# 简单的内容生成函数，避免依赖faker
def generate_sentence(words=10):
    """生成简单句子"""
    adjectives = ['精彩', '有趣', '实用', '深入', '全面', '专业', '详细', '系统']
    nouns = ['技术', '知识', '经验', '教程', '指南', '分享', '解析', '探讨']
    verbs = ['介绍', '讲解', '分析', '讨论', '分享', '总结', '探索', '推荐']
    
    sentence = []
    for _ in range(words):
        word_type = random.choice([adjectives, nouns, verbs])
        sentence.append(random.choice(word_type))
    
    return ''.join(sentence) + '。'

def generate_paragraph(sentences=3):
    """生成简单段落"""
    return ''.join([generate_sentence(random.randint(8, 15)) for _ in range(sentences)])


def create_superuser():
    """创建超级用户"""
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='admin123'
        )
        print('超级用户创建成功: admin/admin123')
    else:
        print('超级用户已存在')


def create_authors(num=3):
    """创建普通作者用户"""
    authors = []
    names = ['张三', '李四', '王五', '赵六', '钱七']
    
    for i in range(min(num, len(names))):
        username = f'author{i+1}'
        if not User.objects.filter(username=username).exists():
            user = User.objects.create_user(
                username=username,
                email=f'{username}@example.com',
                password='password123'
            )
            user.first_name = names[i]
            user.save()
            print(f'作者创建成功: {username}')
            authors.append(user)
        else:
            authors.append(User.objects.get(username=username))
    return authors


def create_categories(num=8):
    """创建分类"""
    categories = [
        '技术', '生活', '旅行', '美食', '摄影', '音乐', '电影', '阅读',
        '编程', '设计', 'AI人工智能', '前端开发', '后端开发', '移动开发'
    ]
    
    created_categories = []
    for category_name in categories[:num]:
        category, created = Category.objects.get_or_create(
            name=category_name,
            defaults={
                'slug': category_name.lower().replace(' ', '-'),
                'description': generate_sentence(20)
            }
        )
        if created:
            print(f'分类创建成功: {category_name}')
        created_categories.append(category)
    return created_categories


def create_tags(num=20):
    """创建标签"""
    tags = [
        'Python', 'JavaScript', 'Django', 'Flask', 'React', 'Vue', 'MySQL', 'PostgreSQL',
        'Linux', 'Docker', 'Git', '算法', '数据结构', '机器学习', 'CSS',
        'HTML', 'Node.js', '微服务', 'DevOps', '测试', '性能优化', '安全'
    ]
    
    created_tags = []
    for tag_name in tags[:num]:
        tag, created = Tag.objects.get_or_create(
            name=tag_name,
            defaults={'slug': tag_name.lower().replace(' ', '-')}
        )
        if created:
            print(f'标签创建成功: {tag_name}')
        created_tags.append(tag)
    return created_tags


def create_posts(authors, categories, tags, num=30):
    """创建文章"""
    # 文章标题示例
    titles = [
        'Django框架入门到精通',
        'Python数据分析实战',
        'React Hooks完全指南',
        'Vue3组合式API深度解析',
        '数据库性能优化技巧',
        'Docker容器化部署实践',
        'Git版本控制最佳实践',
        '机器学习算法原理与应用',
        '前端性能优化全面总结',
        '后端架构设计原则'
    ]
    
    posts_created = 0
    for i in range(num):
        # 随机选择标题或生成新标题
        if i < len(titles):
            title = titles[i]
        else:
            title = generate_sentence(5).replace('。', '')
        
        # 生成文章内容
        paragraphs = []
        for _ in range(random.randint(3, 5)):
            paragraphs.append(generate_paragraph(random.randint(2, 4)))
        content = '\n\n'.join(paragraphs)
        
        # 随机选择作者
        author = random.choice(authors)
        
        # 随机选择分类
        category = random.choice(categories)
        
        # 随机生成发布日期
        days_ago = random.randint(1, 365)
        published_date = datetime.datetime.now() - datetime.timedelta(days=days_ago)
        
        # 创建文章
        post = Post.objects.create(
            title=title,
            slug=title.lower().replace(' ', '-').replace('\', '').replace('/', ''),
            author=author,
            category=category,
            content=content,
            excerpt=content[:200] + '...' if len(content) > 200 else content,
            status='published',
            published_date=published_date,
            views=random.randint(100, 5000),
            likes=random.randint(0, 300),
            meta_title=title,
            meta_description=content[:150],
            meta_keywords=','.join(random.sample([tag.name for tag in tags], k=random.randint(3, 6))),
            is_featured=random.random() > 0.8,  # 20%概率为精选
            is_sticky=random.random() > 0.95  # 5%概率为置顶
        )
        
        # 添加随机标签（3-5个）
        num_tags = random.randint(3, 5)
        selected_tags = random.sample(tags, k=num_tags)
        post.tags.set(selected_tags)
        
        posts_created += 1
        if posts_created % 10 == 0:
            print(f'已创建 {posts_created} 篇文章')
    
    print(f'文章创建完成，共创建 {posts_created} 篇文章')


def create_comments(posts, num=100):
    """创建评论和回复"""
    comments_created = 0
    user_names = ['小明', '小红', '小李', '小张', '小王', '小刘', '小陈', '小杨']
    
    # 先创建顶级评论
    top_level_comments = []
    for i in range(min(num, 80)):
        post = random.choice(posts)
        
        # 评论创建时间应在文章发布时间之后
        days_after_publish = random.randint(0, (datetime.datetime.now() - post.published_date).days)
        created_at = post.published_date + datetime.timedelta(days=days_after_publish)
        
        comment = Comment.objects.create(
            post=post,
            name=random.choice(user_names),
            email=f'user{i}@example.com',
            website=f'http://example.com/user{i}' if random.random() > 0.5 else '',
            content=generate_paragraph(random.randint(1, 2)),
            is_approved=True,  # 全部通过审核
            created_at=created_at
        )
        
        top_level_comments.append(comment)
        comments_created += 1
        
        if comments_created % 50 == 0:
            print(f'已创建 {comments_created} 条评论')
    
    # 为部分顶级评论创建回复（最多20条回复）
    replies_to_create = min(num - comments_created, 20)
    for i in range(replies_to_create):
        parent_comment = random.choice([c for c in top_level_comments if random.random() > 0.5])
        
        # 回复时间应在父评论创建时间之后
        days_after_comment = random.randint(0, (datetime.datetime.now() - parent_comment.created_at).days)
        created_at = parent_comment.created_at + datetime.timedelta(days=days_after_comment)
        
        Comment.objects.create(
            post=parent_comment.post,
            name=random.choice(user_names),
            email=f'reply{i}@example.com',
            website=f'http://example.com/reply{i}' if random.random() > 0.5 else '',
            content=generate_paragraph(random.randint(1, 2)),
            parent=parent_comment,
            is_approved=True,  # 全部通过审核
            created_at=created_at
        )
        
        comments_created += 1
        
        if comments_created % 50 == 0:
            print(f'已创建 {comments_created} 条评论')
    
    print(f'评论创建完成，共创建 {comments_created} 条评论')


def create_seo_config():
    """创建SEO配置"""
    if not SEOConfig.objects.exists():
        SEOConfig.objects.create(
            site_title='技术博客平台',
            site_description='分享技术经验，交流学习心得',
            site_keywords='技术博客,Python,Django,前端开发,后端开发',
            canonical_url='http://127.0.0.1:8000',
            robots_txt='User-agent: *\nAllow: /\nDisallow: /admin/',
            google_analytics='UA-XXXXXXXX-X',
            baidu_analytics='baidu_analytics_code'
        )
        print('SEO配置创建成功')
    else:
        print('SEO配置已存在')


def main():
    """主函数"""
    print('开始生成测试数据...')
    
    # 创建超级用户
    create_superuser()
    
    # 创建作者
    authors = create_authors(num=5)
    
    # 创建分类
    categories = create_categories(num=10)
    
    # 创建标签
    tags = create_tags(num=20)
    
    # 创建文章
    create_posts(authors, categories, tags, num=30)
    
    # 获取所有已发布文章用于创建评论
    posts = Post.objects.filter(status='published')
    
    # 创建评论
    create_comments(posts, num=100)
    
    # 创建SEO配置
    create_seo_config()
    
    print('\n测试数据生成完成！')
    print(f'\n数据统计:')
    print(f'- 作者: {User.objects.count()}')
    print(f'- 分类: {Category.objects.count()}')
    print(f'- 标签: {Tag.objects.count()}')
    print(f'- 文章: {Post.objects.count()}')
    print(f'- 评论: {Comment.objects.count()}')


if __name__ == '__main__':
    main()