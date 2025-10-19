import os
import sys

# 获取Django项目的设置模块
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tare_project.settings')

# 导入Django设置
import django
django.setup()

# 设置超级用户密码
from django.contrib.auth import get_user_model
User = get_user_model()
try:
    user = User.objects.get(username='admin')
    user.set_password('admin123')
    user.save()
    print('密码设置成功！')
except User.DoesNotExist:
    print('用户不存在！')