from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile, name='profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('delete-profile/', views.delete_profile, name='delete_profile'),
    path('courses/', views.courses, name='courses'),
    path('logout/', views.logout_view, name='logout'),

    path('start-course/<int:course_id>/', views.start_course, name='start_course'),
    path('my-courses/', views.my_courses, name='my_courses'),
    path('drop-course/<int:enrollment_id>/', views.drop_course, name='drop_course'),
    path('complete-course/<int:enrollment_id>/', views.complete_course, name='complete_course'),
    path('course-detail/<int:enrollment_id>/', views.course_detail, name='course_detail'),

    path(
        'toggle-lesson/<int:enrollment_id>/<int:lesson_id>/',
        views.toggle_lesson_completion,
        name='toggle_lesson_completion'
    ),


    path('admin-register/', views.admin_register, name='admin_register'),
    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-logout/', views.admin_logout, name='admin_logout'),

    path('admin-panel/dashboard/', views.admin_dashboard, name='admin_dashboard'),

    path('admin-panel/students/', views.admin_student_list, name='admin_student_list'),
    path('admin-panel/students/<int:student_id>/', views.admin_student_detail, name='admin_student_detail'),
    path('admin-panel/students/<int:student_id>/edit/', views.admin_student_edit, name='admin_student_edit'),
    path('admin-panel/students/<int:student_id>/delete/', views.admin_student_delete, name='admin_student_delete'),
    path('admin-panel/students/<int:student_id>/block/', views.admin_student_block, name='admin_student_block'),
    path('admin-panel/courses/', views.admin_courses, name='admin_courses'),
    path('admin-panel/courses/add/', views.add_course, name='add_course'),
    path('admin-panel/courses/<int:course_id>/edit/', views.edit_course, name='edit_course'),
    path('admin-panel/courses/<int:course_id>/delete/', views.delete_course, name='delete_course'),
    path('admin-panel/courses/<int:course_id>/view/', views.view_course, name='view_course'),
    path('admin-panel/lessons/', views.admin_lessons, name='admin_lessons'),
    path('admin-panel/lessons/add/', views.add_lesson, name='add_lesson'),
    path('admin-panel/lessons/<int:lesson_id>/edit/', views.edit_lesson, name='edit_lesson'),
    path('admin-panel/lessons/<int:lesson_id>/delete/', views.delete_lesson, name='delete_lesson'),
    path('admin-panel/pending-enrollments/', views.pending_enrollments, name='pending_enrollments'),
    path('admin-panel/approve-enrollment/<int:enrollment_id>/', views.approve_enrollment, name='approve_enrollment'),
    path('admin-panel/reject-enrollment/<int:enrollment_id>/', views.reject_enrollment, name='reject_enrollment'),
    
]

