from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Student, Course, Grade

def index(request):
    """首页"""
    student_count = Student.objects.count()
    course_count = Course.objects.count()
    grade_count = Grade.objects.count()
    
    context = {
        'student_count': student_count,
        'course_count': course_count,
        'grade_count': grade_count,
    }
    return render(request, 'student_system/index.html', context)

def student_list(request):
    """学生列表"""
    students = Student.objects.all()
    return render(request, 'student_system/student_list.html', {'students': students})

def student_detail(request, student_id):
    """学生详情"""
    student = get_object_or_404(Student, student_id=student_id)
    grades = Grade.objects.filter(student=student)
    return render(request, 'student_system/student_detail.html', {
        'student': student,
        'grades': grades
    })

def course_list(request):
    """课程列表"""
    courses = Course.objects.all()
    return render(request, 'student_system/course_list.html', {'courses': courses})

def course_detail(request, course_id):
    """课程详情"""
    course = get_object_or_404(Course, course_id=course_id)
    grades = Grade.objects.filter(course=course)
    return render(request, 'student_system/course_detail.html', {
        'course': course,
        'grades': grades
    })

def grade_list(request):
    """成绩列表"""
    grades = Grade.objects.all()
    return render(request, 'student_system/grade_list.html', {'grades': grades})
