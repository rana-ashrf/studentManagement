from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Count,Q
from django.core.mail import send_mail
from django.conf import settings
from django.utils.timezone import now
from django.contrib import messages
from functools import wraps
import math
from .decorators import admin_required
from . models import AdminUser,Student,Course,Lesson,Enrollment,LessonProgress
from .forms import AdminRegisterForm,AdminLoginForm,AdminStudentUpdateForm,CourseForm,LessonForm,StudentRegisterForm,StudentUpdateForm

# -----------------------------
# STUDENT ACCESS CONTROL
# -----------------------------
def student_required(view_func):
    @wraps(view_func)
    @login_required(login_url='login')
    def wrapper(request, *args, **kwargs):
        if request.user.is_superuser:
            return redirect('login')

        if request.user.is_blocked:
            logout(request)
            messages.error(request, "Your account has been blocked by admin.")
            return redirect('login')
        return view_func(request, *args, **kwargs)

    return wrapper


# -----------------------------
# HOME
# -----------------------------
def home(request):
    return render(request, 'home.html')


# -----------------------------
# REGISTER
# -----------------------------
def register(request):
    if request.method == 'POST':
        form = StudentRegisterForm(request.POST, request.FILES)

        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = True
            user.save()

            send_mail(
                'Registration Successful',
                f"Hi {user.username},\n\nWelcome! You have successfully registered in Student Management System.",
                settings.EMAIL_HOST_USER,
                [user.email],
                fail_silently=False,
            )

            return redirect('login')
    else:
        form = StudentRegisterForm()

    return render(request, 'register.html', {'form': form})


# -----------------------------
# LOGIN
# -----------------------------
def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        print("TRY LOGIN:", email, password)

        user = authenticate(request, username=email, password=password)

        print("AUTH RESULT:", user)

        if user:
            print("IS ACTIVE:", user.is_active)
            print("IS BLOCKED:", user.is_blocked)

            if not user.is_active:
                return render(request, 'login.html', {'error': 'Inactive account'})

            if user.is_blocked:
                messages.error(request, "Your account has been blocked by admin.")
                return render(request, 'login.html', {'error': 'Blocked account'})

            login(request, user)
            return redirect('dashboard')

        return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')


# -----------------------------
# DASHBOARD
# -----------------------------

@login_required(login_url='login')
@student_required
def dashboard(request):
    enrollments = Enrollment.objects.filter(student=request.user)

    enrolled_count = enrollments.count()
    completed_count = enrollments.filter(status='Completed').count()
    dropped_count = enrollments.filter(status='Dropped').count()
    progress_count = enrollments.filter(status='In Progress').count()

    recent_courses = enrollments.order_by('-id')[:3]

    if enrolled_count > 0:
        total_progress = 0

        for enroll in enrollments:
            total_progress += enroll.progress or 0

        overall_progress = round(total_progress / enrolled_count)
    else:
        overall_progress = 0

    circle_length = 440
    circle_offset = circle_length - (circle_length * overall_progress / 100)

    context = {
        'show_sidebar':True,
        'enrolled_count': enrolled_count,
        'completed_count': completed_count,
        'progress_count': progress_count,
        'dropped_count': dropped_count,
        'recent_courses': recent_courses,
        'overall_progress': overall_progress,
        'circle_offset': circle_offset,
    }

    return render(request, 'dashboard.html', context)


# -----------------------------
# PROFILE
# -----------------------------
@student_required
def profile(request):
    return render(request, "profile.html", {"show_sidebar": True})


@student_required
def edit_profile(request):
    if request.method == 'POST':
        form = StudentUpdateForm(request.POST, request.FILES, instance=request.user)

        if form.is_valid():
            form.save()
            return redirect('profile')
        else:
            print(form.errors)  # 🔥 IMPORTANT FOR DEBUG

    else:
        form = StudentUpdateForm(instance=request.user)

    return render(request, 'edit_profile.html', {'form': form})


@student_required
def delete_profile(request):
    if request.method == 'POST':
        request.user.delete()
        return redirect('register')

    return render(request, 'delete_confirm.html')


# -----------------------------
# COURSES
# -----------------------------
@student_required
def courses(request):
    published_courses = Course.objects.filter(
        status='Published'
    ).order_by('-created_at')

    enrollments = Enrollment.objects.filter(
        student=request.user
    )

    enrollment_status = {}

    for enrollment in enrollments:
        enrollment_status[enrollment.course.id] = {
            'status': enrollment.status,
            'enrollment_id': enrollment.id
        }

    return render(request, "courses.html", {
        "show_sidebar": True,
        "courses": published_courses,
        "enrollment_status": enrollment_status
    })


@student_required
def start_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    enrollment, created = Enrollment.objects.get_or_create(
        student=request.user,
        course=course,
        defaults={
            'status': 'Pending',
            'progress': 0
        }
    )

    if created:
        messages.success(request, "Your enrollment request is sent to admin.")
    elif enrollment.status == 'Pending':
        messages.info(request, "Your request is already pending.")
    elif enrollment.status == 'Rejected':
        messages.error(request, "Your enrollment request was rejected.")
    elif enrollment.status == 'In Progress':
        return redirect('course_detail', enrollment_id=enrollment.id)
    elif enrollment.status == 'Completed':
        return redirect('course_detail', enrollment_id=enrollment.id)

    return redirect('courses')


# -----------------------------
# MY COURSES
# -----------------------------
@student_required
def my_courses(request):
    enrollments = Enrollment.objects.filter(
        student=request.user,
        status__in=['In Progress', 'Completed']
    )

    return render(request, "my_courses.html", {
        "show_sidebar": True,
        "all_courses": enrollments,
        "in_progress": enrollments.filter(status='In Progress'),
        "completed": enrollments.filter(status='Completed'),
    })


# -----------------------------
# DROP COURSE
# -----------------------------
@student_required
def drop_course(request, enrollment_id):
    enrollment = get_object_or_404(
        Enrollment,
        id=enrollment_id,
        student=request.user
    )

    if enrollment.status == 'Completed':
        messages.error(request, "Completed courses cannot be dropped.")
        return redirect('course_detail', enrollment_id=enrollment.id)

    enrollment.delete()

    messages.success(request, "Course dropped successfully. You can enroll again by sending a new request.")
    return redirect('courses')

# -----------------------------
# COMPLETE COURSE
# -----------------------------
@student_required
def complete_course(request, enrollment_id):
    enrollment = get_object_or_404(
        Enrollment,
        id=enrollment_id,
        student=request.user
    )

    enrollment.status = 'Completed'
    enrollment.progress = 100
    enrollment.completed_at = now()
    enrollment.save()

    messages.success(request, "Course completed successfully!")
    return redirect('course_detail', enrollment_id=enrollment.id)


# -----------------------------
# COURSE DETAIL
# -----------------------------
@student_required
def course_detail(request, enrollment_id):
    enrollment = get_object_or_404(
        Enrollment,
        id=enrollment_id,
        student=request.user
    )

    
    if enrollment.status == 'Dropped':
        messages.warning(
            request,
            "You restarted a dropped course. Progress may reset."
        )

    if enrollment.status != 'In Progress' and enrollment.status != 'Completed':
        messages.error(request, "You cannot start this course until admin approves it.")
        return redirect('my_courses')

    lessons = enrollment.course.lessons.filter(status='Published')

    completed_lessons = LessonProgress.objects.filter(
        enrollment=enrollment,
        completed=True
    ).values_list('lesson_id', flat=True)

    return render(request, 'student/course_detail.html', {
        'show_sidebar': True,
        'enrollment': enrollment,
        'lessons': lessons,
        'completed_lessons': completed_lessons,
    })



@student_required
def toggle_lesson_completion(request, enrollment_id, lesson_id):
    enrollment = get_object_or_404(
        Enrollment,
        id=enrollment_id,
        student=request.user
    )

    lesson = get_object_or_404(
        Lesson,
        id=lesson_id,
        course=enrollment.course
    )

    progress_obj, created = LessonProgress.objects.get_or_create(
        enrollment=enrollment,
        lesson=lesson
    )

    progress_obj.completed = not progress_obj.completed
    progress_obj.save()

    total_lessons = enrollment.course.lessons.count()

    completed_lessons = LessonProgress.objects.filter(
        enrollment=enrollment,
        completed=True
    ).count()

    if total_lessons > 0:
        enrollment.progress = round((completed_lessons / total_lessons) * 100)
    else:
        enrollment.progress = 0

    if enrollment.progress == 100:
        enrollment.status = 'Completed'
        enrollment.completed_at = now()
    else:
        enrollment.status = 'In Progress'

    enrollment.save()

    return redirect('course_detail', enrollment_id=enrollment.id)

# -----------------------------
# LOGOUT
# -----------------------------
def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('home')


def admin_register(request):
    if request.method == 'POST':
        form = AdminRegisterForm(request.POST)
        if form.is_valid():
            admin = form.save(commit=False)
            admin.save()
            return redirect('admin_login')
    else:
        form = AdminRegisterForm()

    return render(request, 'admin/admin_register.html', {'form': form})


def admin_login(request):
    error = None

    if request.method == 'POST':
        form = AdminLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']

            try:
                admin = AdminUser.objects.get(email=email)
                if admin.check_password(password):
                    request.session['admin_id'] = admin.id
                    request.session['admin_username'] = admin.username
                    return redirect('admin_dashboard')
                else:
                    error = 'Invalid password'
            except AdminUser.DoesNotExist:
                error = 'Admin not found'
    else:
        form = AdminLoginForm()

    return render(request, 'admin/admin_login.html', {
        'form': form,
        'error': error
    })

def admin_logout(request):
    request.session.flush()
    return redirect('admin_login')


@admin_required
def admin_dashboard(request):
    total_students = Student.objects.count()
    total_courses = Course.objects.count()
    total_lessons = Lesson.objects.count()
    total_enrollments = Enrollment.objects.count()

    recent_enrollments = Enrollment.objects.select_related(
        'student', 'course'
    ).order_by('-enrolled_at')[:5]

    top_courses = Course.objects.annotate(
        student_count=Count('enrollments')
    ).order_by('-student_count')[:5]

    for course in top_courses:
        course.lesson_count = Lesson.objects.filter(course=course).count()

    recent_lessons = Lesson.objects.select_related(
        'course'
    ).order_by('-id')[:5]

    context = {
        'total_students': total_students,
        'total_courses': total_courses,
        'total_lessons': total_lessons,
        'total_enrollments': total_enrollments,
        'recent_enrollments': recent_enrollments,
        'top_courses': top_courses,
        'recent_lessons': recent_lessons,
        'published_courses': total_courses,
        'draft_courses': 0,
        'archived_courses': 0,
        'admin_username': request.session.get('admin_username')
    }

    return render(request, 'admin/admin_dashboard.html', context)

@admin_required
def admin_student_list(request):
    query = request.GET.get('q')

    students = Student.objects.all().order_by('-date_joined')

    if query:
        students = students.filter(
            Q(username__icontains=query) |
            Q(email__icontains=query)
        )

    total_students = Student.objects.count()
    active_students = Student.objects.filter(is_blocked=False).count()
    blocked_students = Student.objects.filter(is_blocked=True).count()

    context = {
        'students': students,
        'total_students': total_students,
        'active_students': active_students,
        'blocked_students': blocked_students,
        'query': query,
        'admin_username': request.session.get('admin_username')
    }

    return render(request, 'admin/student_list.html', context)


@admin_required
def admin_student_detail(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    context = {
        'student': student,
        'admin_username': request.session.get('admin_username')
    }

    return render(request, 'admin/student_detail.html', context)


@admin_required
def admin_student_edit(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    if request.method == 'POST':
        form = AdminStudentUpdateForm(
            request.POST,
            request.FILES,
            instance=student
        )

        if form.is_valid():
            student = form.save(commit=False)
            student.is_active = True   
            student.save()

            messages.success(request, "Student updated successfully.")
            return redirect('admin_student_list')

    else:
        form = AdminStudentUpdateForm(instance=student)

    return render(request, 'admin/student_edit.html', {
        'form': form,
        'student': student,
        'admin_username': request.session.get('admin_username')
    })

@admin_required
def admin_student_delete(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    if request.method == 'POST':
        student.delete()
        messages.success(request, "Student deleted successfully.")
        return redirect('admin_student_list')

    context = {
        'student': student,
        'admin_username': request.session.get('admin_username')
    }

    return render(request, 'admin/student_delete.html', context)


@admin_required
def admin_student_block(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    student.is_blocked = not student.is_blocked
    student.save()

    if student.is_blocked:
        messages.warning(request, f"{student.username} has been blocked successfully.")
    else:
        messages.success(request, f"{student.username} has been unblocked successfully.")

    return redirect('admin_student_list')


@admin_required
def admin_courses(request):
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')

    courses = Course.objects.all().order_by('-created_at')

    if search_query:
        courses = courses.filter(
            Q(title__icontains=search_query) |
            Q(category__icontains=search_query) |
            Q(instructor__icontains=search_query)
        )

    if status_filter:
        courses = courses.filter(status=status_filter)

    context = {
        'courses': courses,
        'total_courses': Course.objects.count(),
        'published_courses': Course.objects.filter(status='Published').count(),
        'draft_courses': Course.objects.filter(status='Draft').count(),
        'archived_courses': Course.objects.filter(status='Archived').count(),
        'admin_username': request.session.get('admin_username'),
    }

    return render(request, 'admin/admin_courses.html', context)


@admin_required
def add_course(request):
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            messages.success(request, "Course added successfully!")
            return redirect('admin_courses')

    else:
        form = CourseForm()

    return render(request, 'admin/add_course.html', {
        'form': form,
        'admin_username': request.session.get('admin_username')
    })

@admin_required
def edit_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    if request.method == 'POST':
        form = CourseForm(
            request.POST,
            request.FILES,
            instance=course
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Course updated successfully!")
            return redirect('admin_courses')

    else:
        form = CourseForm(instance=course)

    return render(request, 'admin/edit_course.html', {
        'form': form,
        'course': course,
        'admin_username': request.session.get('admin_username')
    })

@admin_required
def delete_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    if request.method == 'POST':
        course.delete()
        messages.success(request, "Course deleted successfully.")
        return redirect('admin_courses')

    return render(request, 'admin/delete_course.html', {
        'course': course,
        'admin_username': request.session.get('admin_username')
    })

@admin_required
def view_course(request, course_id):
    course = get_object_or_404(Course, id=course_id)

    lessons = course.lessons.all()
    students_count = Enrollment.objects.filter(course=course).count()

    return render(request, 'admin/view_course.html', {
        'course': course,
        'lessons': lessons,
        'students_count': students_count,
        'admin_username': request.session.get('admin_username')
    })

@admin_required
def admin_lessons(request):
    search_query = request.GET.get('search', '')
    course_filter = request.GET.get('course', '')
    status_filter = request.GET.get('status', '')

    lessons = Lesson.objects.select_related('course').all().order_by('course', 'order')

    if search_query:
        lessons = lessons.filter(
            Q(title__icontains=search_query) |
            Q(course__title__icontains=search_query)
        )

    if course_filter:
        lessons = lessons.filter(course_id=course_filter)

    if status_filter:
        lessons = lessons.filter(status=status_filter)

    context = {
        'lessons': lessons,
        'courses': Course.objects.all(),
        'search_query': search_query,
        'course_filter': course_filter,
        'status_filter': status_filter,
        'admin_username': request.session.get('admin_username'),
    }

    return render(request, 'admin/admin_lessons.html', context)


@admin_required
def add_lesson(request):
    if request.method == 'POST':
        form = LessonForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Lesson added successfully.")
            return redirect('admin_lessons')
    else:
        form = LessonForm()

    return render(request, 'admin/add_lesson.html', {
        'form': form,
        'admin_username': request.session.get('admin_username')
    })


@admin_required
def edit_lesson(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)

    if request.method == 'POST':
        form = LessonForm(request.POST, instance=lesson)

        if form.is_valid():
            form.save()
            messages.success(request, "Lesson updated successfully.")
            return redirect('admin_lessons')
    else:
        form = LessonForm(instance=lesson)

    return render(request, 'admin/edit_lesson.html', {
        'form': form,
        'lesson': lesson,
        'admin_username': request.session.get('admin_username')
    })


@admin_required
def delete_lesson(request, lesson_id):
    lesson = get_object_or_404(Lesson, id=lesson_id)

    if request.method == 'POST':
        lesson.delete()
        messages.success(request, "Lesson deleted successfully.")
        return redirect('admin_lessons')

    return render(request, 'admin/delete_lesson.html', {
        'lesson': lesson,
        'admin_username': request.session.get('admin_username')
    })

@admin_required
def pending_enrollments(request):
    enrollments = Enrollment.objects.select_related(
        'student', 'course'
    ).filter(
        status__in=['Pending', 'Rejected']
    ).order_by('-enrolled_at')

    return render(request, 'admin/pending_enrollments.html', {
        'enrollments': enrollments,
        'admin_username': request.session.get('admin_username')
    })

@admin_required
def approve_enrollment(request, enrollment_id):
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    enrollment.status = 'In Progress'
    enrollment.save()

    messages.success(request, "Enrollment approved.")
    return redirect('pending_enrollments')


@admin_required
def reject_enrollment(request, enrollment_id):
    enrollment = get_object_or_404(Enrollment, id=enrollment_id)
    enrollment.status = 'Rejected'
    enrollment.save()

    messages.warning(request, "Enrollment rejected.")
    return redirect('pending_enrollments')