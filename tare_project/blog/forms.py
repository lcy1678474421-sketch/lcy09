from django import forms
from .models import Comment


class CommentForm(forms.ModelForm):
    """评论表单"""
    parent_id = forms.IntegerField(widget=forms.HiddenInput(), required=False)
    
    class Meta:
        model = Comment
        fields = ('name', 'email', 'website', 'content')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '您的昵称', 'required': 'required'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': '您的邮箱', 'required': 'required'}),
            'website': forms.URLInput(attrs={'class': 'form-control', 'placeholder': '请输入您的个人网站（可选）'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'placeholder': '请输入评论内容', 'rows': 5, 'required': 'required'}),
        }
        labels = {
            'name': '昵称',
            'email': '邮箱',
            'website': '个人网站',
            'content': '评论内容',
        }
    
    def clean_email(self):
        """验证邮箱格式"""
        email = self.cleaned_data.get('email')
        if email and not email.strip():  # 检查是否只有空白字符
            raise forms.ValidationError('邮箱不能为空')
        return email
    
    def clean_content(self):
        """验证评论内容"""
        content = self.cleaned_data.get('content')
        if not content or not content.strip():
            raise forms.ValidationError('评论内容不能为空')
        if len(content.strip()) < 5:
            raise forms.ValidationError('评论内容至少需要5个字符')
        return content