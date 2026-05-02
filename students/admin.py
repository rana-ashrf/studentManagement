from django.contrib import admin
from .models import Student,Course,Enrollment,Lesson,AdminUser,LessonProgress

admin.site.register(Student)
admin.site.register(Course)
admin.site.register(Enrollment)
admin.site.register(Lesson)
admin.site.register(AdminUser)
admin.site.register(LessonProgress)
