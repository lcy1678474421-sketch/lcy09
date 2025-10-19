from django.db import models
from django.utils import timezone

class Student(models.Model):
    """学生模型"""
    student_id = models.CharField('学号', max_length=20, unique=True, primary_key=True)
    name = models.CharField('姓名', max_length=50)
    gender = models.BooleanField('性别', choices=((True, '男'), (False, '女')))
    birth_date = models.DateField('出生日期')
    admission_date = models.DateField('入学日期')
    major = models.CharField('专业', max_length=100)
    class_name = models.CharField('班级', max_length=50)
    phone = models.CharField('电话', max_length=20, blank=True)
    email = models.EmailField('邮箱', blank=True)
    address = models.CharField('地址', max_length=200, blank=True)
    status = models.CharField('状态', max_length=20, default='在读')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    def __str__(self):
        return f'{self.student_id} - {self.name}'
    
    class Meta:
        verbose_name = '学生'
        verbose_name_plural = '学生'

class Course(models.Model):
    """课程模型"""
    course_id = models.CharField('课程号', max_length=20, unique=True, primary_key=True)
    name = models.CharField('课程名称', max_length=100)
    credit = models.FloatField('学分')
    hours = models.IntegerField('学时')
    description = models.TextField('课程描述', blank=True)
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    def __str__(self):
        return f'{self.course_id} - {self.name}'
    
    class Meta:
        verbose_name = '课程'
        verbose_name_plural = '课程'

class Grade(models.Model):
    """成绩模型"""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, verbose_name='学生')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name='课程')
    score = models.FloatField('成绩')
    semester = models.CharField('学期', max_length=20)
    year = models.IntegerField('学年')
    created_at = models.DateTimeField('创建时间', auto_now_add=True)
    updated_at = models.DateTimeField('更新时间', auto_now=True)
    
    def __str__(self):
        return f'{self.student} - {self.course} - {self.score}'
    
    class Meta:
        verbose_name = '成绩'
        verbose_name_plural = '成绩'
        unique_together = ('student', 'course', 'semester', 'year')  # 确保同一学生在同一学期的同一课程只有一个成绩
