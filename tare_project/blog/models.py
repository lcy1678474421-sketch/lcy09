from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils.text import slugify
from django.db.models.signals import pre_save
from django.dispatch import receiver

class Category(models.Model):
    """博客分类模型"""
    name = models.CharField('分类名称', max_length=100)
    slug = models.SlugField('URL别名', unique=True, max_length=100)
    description = models.TextField('分类描述', blank=True, help_text='简要描述分类内容')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        verbose_name = '分类'
        verbose_name_plural = '分类'
        ordering = ('-created_at',)
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('blog:category_detail', args=[self.slug])
    
    def get_posts_count(self):
        """获取该分类下已发布文章数量"""
        return self.posts.filter(status='published').count()

class Tag(models.Model):
    """博客标签模型"""
    name = models.CharField('标签名称', max_length=50)
    slug = models.SlugField('URL别名', unique=True, max_length=50)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        verbose_name = '标签'
        verbose_name_plural = '标签'
        ordering = ('-created_at',)
    
    def __str__(self):
        return self.name
    
    def get_absolute_url(self):
        return reverse('blog:tag_detail', args=[self.slug])
    
    def get_posts_count(self):
        """获取该标签下已发布文章数量"""
        return self.posts.filter(status='published').count()

class Post(models.Model):
    """博客文章模型"""
    STATUS_CHOICES = (
        ('draft', '草稿'),
        ('published', '已发布'),
    )
    
    title = models.CharField('标题', max_length=200)
    slug = models.SlugField('URL别名', unique_for_date='published_date', max_length=200)
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='作者', related_name='blog_posts')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name='分类', related_name='posts')
    tags = models.ManyToManyField(Tag, verbose_name='标签', blank=True, related_name='posts')
    content = models.TextField('内容')
    excerpt = models.TextField('摘要', blank=True, help_text='文章摘要，用于列表页展示')
    cover_image = models.ImageField('封面图片', upload_to='blog/covers/%Y/%m/%d/', blank=True, null=True)
    status = models.CharField('状态', max_length=10, choices=STATUS_CHOICES, default='draft')
    views = models.PositiveIntegerField('浏览量', default=0, editable=False)
    likes = models.PositiveIntegerField('点赞数', default=0)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    published_date = models.DateTimeField('发布时间', blank=True, null=True)
    
    # SEO字段
    meta_title = models.CharField('Meta标题', max_length=200, blank=True, help_text='用于SEO的页面标题')
    meta_description = models.TextField('Meta描述', blank=True, help_text='用于SEO的页面描述')
    meta_keywords = models.CharField('Meta关键词', max_length=255, blank=True, help_text='用于SEO的关键词，用逗号分隔')
    
    # 特殊标记
    is_featured = models.BooleanField('是否精选', default=False, help_text='精选文章可在首页特殊展示')
    is_sticky = models.BooleanField('是否置顶', default=False, help_text='置顶文章在列表页优先显示')
    
    class Meta:
        verbose_name = '文章'
        verbose_name_plural = '文章'
        ordering = ('-is_sticky', '-published_date')
    
    def __str__(self):
        return self.title
    
    def publish(self):
        """发布文章"""
        self.status = 'published'
        self.published_date = timezone.now()
        self.save()
    
    def get_absolute_url(self):
        """获取文章详情页URL"""
        if self.published_date:
            return reverse('blog:post_detail', args=[self.published_date.year,
                                                      self.published_date.month,
                                                      self.published_date.day,
                                                      self.slug])
        return '#'
    
    def increment_views(self):
        """增加浏览量"""
        self.views += 1
        self.save(update_fields=['views'])
    
    def get_previous_post(self):
        """获取上一篇文章"""
        return self.get_previous_by_published_date(status='published')
    
    def get_next_post(self):
        """获取下一篇文章"""
        return self.get_next_by_published_date(status='published')
    
    def get_comments_count(self):
        """获取已审核评论数量"""
        return self.comments.filter(is_approved=True).count()
    
    def save(self, *args, **kwargs):
        """保存前处理"""
        # 如果未提供摘要，自动生成
        if not self.excerpt and self.content:
            # 截取内容前200个字符作为摘要
            self.excerpt = self.content[:200] + ('...' if len(self.content) > 200 else '')
        
        # 如果未提供meta标题，使用文章标题
        if not self.meta_title:
            self.meta_title = self.title
        
        super().save(*args, **kwargs)

class Comment(models.Model):
    """博客评论模型"""
    post = models.ForeignKey(Post, on_delete=models.CASCADE, verbose_name='文章', related_name='comments')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies', verbose_name='父评论')
    name = models.CharField('姓名', max_length=50)
    email = models.EmailField('邮箱')
    website = models.URLField('网站', blank=True, help_text='可选，个人网站地址')
    content = models.TextField('评论内容')
    is_approved = models.BooleanField('是否已审核', default=False)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        verbose_name = '评论'
        verbose_name_plural = '评论'
        ordering = ('created_at',)
    
    def __str__(self):
        if self.parent:
            return f'回复 by {self.name} on {self.post.title}'
        return f'评论 by {self.name} on {self.post.title}'
    
    def is_reply(self):
        """判断是否为回复评论"""
        return self.parent is not None
    
    def get_replies_count(self):
        """获取回复数量"""
        return self.replies.filter(is_approved=True).count()

class SEOConfig(models.Model):
    """SEO全局配置模型"""
    site_name = models.CharField('网站名称', max_length=100)
    site_description = models.TextField('网站描述', blank=True)
    default_keywords = models.CharField('默认关键词', max_length=255, blank=True, help_text='网站默认的Meta关键词，用逗号分隔')
    author = models.CharField('作者', max_length=100, blank=True)
    google_analytics = models.CharField('Google Analytics ID', max_length=50, blank=True)
    baidu_tongji = models.CharField('百度统计代码', max_length=100, blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    class Meta:
        verbose_name = 'SEO全局配置'
        verbose_name_plural = 'SEO全局配置'
    
    def __str__(self):
        return self.site_name
    
    @classmethod
    def get_solo(cls):
        """获取或创建唯一的SEO配置实例"""
        instance, created = cls.objects.get_or_create(pk=1)
        return instance

# 信号处理函数，用于自动生成slug
@receiver(pre_save, sender=Post)
def pre_save_post(sender, instance, *args, **kwargs):
    """保存文章前自动生成slug"""
    if not instance.slug:
        instance.slug = slugify(instance.title)

@receiver(pre_save, sender=Category)
def pre_save_category(sender, instance, *args, **kwargs):
    """保存分类前自动生成slug"""
    if not instance.slug:
        instance.slug = slugify(instance.name)

@receiver(pre_save, sender=Tag)
def pre_save_tag(sender, instance, *args, **kwargs):
    """保存标签前自动生成slug"""
    if not instance.slug:
        instance.slug = slugify(instance.name)
