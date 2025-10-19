from django.contrib import admin
from .models import Student, Course, Grade

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'name', 'gender', 'major', 'class_name', 'status')
    search_fields = ('student_id', 'name', 'major', 'class_name')
    list_filter = ('gender', 'major', 'status', 'admission_date')
    ordering = ('student_id',)

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('course_id', 'name', 'credit', 'hours')
    search_fields = ('course_id', 'name')
    list_filter = ('credit',)
    ordering = ('course_id',)

@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'score', 'semester', 'year')
    search_fields = ('student__student_id', 'student__name', 'course__course_id', 'course__name')
    list_filter = ('semester', 'year', 'course')
    ordering = ('year', 'semester', 'student__student_id')
