from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import Category, Tag, Post, Comment, SEOConfig

class CategoryAdmin(admin.ModelAdmin):
    """分类管理类"""
    list_display = ('name', 'slug', 'post_count', 'created_at', 'updated_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ('created_at',)
    readonly_fields = ('created_at', 'updated_at', 'post_count')
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'slug', 'description')
        }),
        ('统计信息', {
            'fields': ('post_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def post_count(self, obj):
        """显示该分类下的文章数量"""
        return obj.get_posts_count()
    post_count.short_description = '文章数量'

class TagAdmin(admin.ModelAdmin):
    """标签管理类"""
    list_display = ('name', 'slug', 'post_count', 'created_at', 'updated_at')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}
    list_filter = ('created_at',)
    readonly_fields = ('created_at', 'updated_at', 'post_count')
    
    def post_count(self, obj):
        """显示该标签下的文章数量"""
        return obj.get_posts_count()
    post_count.short_description = '文章数量'

class PostAdmin(admin.ModelAdmin):
    """文章管理类"""
    list_display = ('title', 'author', 'category', 'status', 'publish_button', 'views', 'comments_count', 'created_at', 'updated_at')
    list_filter = ('status', 'created_at', 'updated_at', 'published_date', 'category', 'author', 'tags')
    search_fields = ('title', 'content', 'excerpt')
    prepopulated_fields = {'slug': ('title',)}
    raw_id_fields = ('author',)
    date_hierarchy = 'published_date'
    readonly_fields = ('created_at', 'updated_at', 'views', 'comments_count', 'cover_image_preview')
    ordering = ('-is_sticky', '-published_date', '-created_at')
    filter_horizontal = ('tags',)
    actions = ['make_published', 'make_draft']
    fieldsets = (
        ('基本信息', {
            'fields': ('title', 'slug', 'author', 'category', 'tags')
        }),
        ('内容', {
            'fields': ('content', 'excerpt', 'cover_image', 'cover_image_preview')
        }),
        ('状态与时间', {
            'fields': ('status', 'is_sticky', 'is_featured', 'published_date')
        }),
        ('SEO设置', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
        ('统计信息', {
            'fields': ('views', 'likes', 'comments_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def publish_button(self, obj):
        """发布按钮"""
        if obj.status == 'draft':
            return format_html('<a class="button" href="javascript:void(0);" onclick="publishPost({});">发布</a>', obj.id)
        return '已发布'
    publish_button.short_description = '发布状态'
    publish_button.allow_tags = True
    
    def comments_count(self, obj):
        """显示评论数量"""
        return obj.get_comments_count()
    comments_count.short_description = '评论数量'
    
    def cover_image_preview(self, obj):
        """显示封面图片预览"""
        if obj.cover_image:
            return format_html('<img src="{}" style="max-width: 300px; max-height: 200px;" />', obj.cover_image.url)
        return '无封面图片'
    cover_image_preview.short_description = '封面预览'
    
    def make_published(self, request, queryset):
        """批量发布文章"""
        updated = queryset.filter(status='draft').update(status='published', published_date=timezone.now())
        self.message_user(request, f'成功发布了 {updated} 篇文章')
    make_published.short_description = '批量发布选中的文章'
    
    def make_draft(self, request, queryset):
        """批量转为草稿"""
        updated = queryset.filter(status='published').update(status='draft')
        self.message_user(request, f'成功将 {updated} 篇文章转为草稿')
    make_draft.short_description = '批量转为草稿'

class ReplyInline(admin.TabularInline):
    """评论回复内联"""
    model = Comment
    fk_name = 'parent'
    extra = 0
    fields = ('name', 'email', 'website', 'content', 'is_approved', 'created_at')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('created_at',)
    
    def has_add_permission(self, request, obj):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return True

class CommentAdmin(admin.ModelAdmin):
    """评论管理类"""
    list_display = ('name', 'post', 'is_reply', 'is_approved', 'created_at', 'updated_at', 'replies_count')
    list_filter = ('is_approved', 'created_at', 'post')
    search_fields = ('name', 'email', 'content', 'post__title')
    readonly_fields = ('created_at', 'updated_at', 'post', 'name', 'email', 'website', 'parent')
    inlines = [ReplyInline]
    actions = ['approve_comments', 'disapprove_comments']
    fieldsets = (
        ('评论信息', {
            'fields': ('post', 'parent', 'name', 'email', 'website', 'content')
        }),
        ('状态', {
            'fields': ('is_approved',)
        }),
        ('时间信息', {
            'fields': ('created_at', 'updated_at', 'replies_count'),
            'classes': ('collapse',)
        }),
    )
    
    def is_reply(self, obj):
        """是否为回复"""
        return obj.is_reply()
    is_reply.short_description = '是否回复'
    is_reply.boolean = True
    
    def replies_count(self, obj):
        """回复数量"""
        return obj.get_replies_count()
    replies_count.short_description = '回复数量'
    
    def approve_comments(self, request, queryset):
        """批量审核通过评论"""
        updated = queryset.update(is_approved=True)
        self.message_user(request, f'成功审核通过了 {updated} 条评论')
    approve_comments.short_description = '批量审核通过选中的评论'
    
    def disapprove_comments(self, request, queryset):
        """批量取消审核通过评论"""
        updated = queryset.update(is_approved=False)
        self.message_user(request, f'成功取消审核通过了 {updated} 条评论')
    disapprove_comments.short_description = '批量取消审核选中的评论'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        # 只允许修改审核状态
        if obj is None:
            return True
        return super().has_change_permission(request, obj)

class SEOConfigAdmin(admin.ModelAdmin):
    """SEO配置管理类"""
    list_display = ('site_name', 'author', 'updated_at')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('基本信息', {
            'fields': ('site_name', 'author')
        }),
        ('SEO信息', {
            'fields': ('site_description', 'default_keywords')
        }),
        ('统计代码', {
            'fields': ('google_analytics', 'baidu_tongji'),
            'classes': ('collapse',)
        }),
        ('时间信息', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_add_permission(self, request):
        """限制只能有一个SEO配置实例"""
        # 检查是否已存在实例
        if SEOConfig.objects.exists():
            return False
        return super().has_add_permission(request)
    
    def change_view(self, request, object_id, form_url='', extra_context=None):
        """修改视图"""
        # 确保始终编辑ID为1的记录
        obj, created = SEOConfig.objects.get_or_create(pk=1)
        if object_id != str(obj.id):
            return super().change_view(request, str(obj.id), form_url, extra_context)
        return super().change_view(request, object_id, form_url, extra_context)
    
    def get_urls(self):
        """自定义URL以总是指向单一实例"""
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path('', self.admin_site.admin_view(self.change_view), {'object_id': '1'}, name='blog_seoconfig_change'),
        ]
        return custom_urls + urls

# 注册模型到admin
admin.site.register(Category, CategoryAdmin)
admin.site.register(Tag, TagAdmin)
admin.site.register(Post, PostAdmin)
admin.site.register(Comment, CommentAdmin)
admin.site.register(SEOConfig, SEOConfigAdmin)

# 自定义admin标题和站点标题
admin.site.site_header = '博客管理系统'
admin.site.site_title = '博客管理系统'
admin.site.index_title = '欢迎使用博客管理系统'
