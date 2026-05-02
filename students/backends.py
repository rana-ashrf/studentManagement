from django.contrib.auth.backends import ModelBackend
from .models import Student

class EmailBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        print("BACKEND CALLED:", username, password)

        try:
            user = Student.objects.get(email=username)
            print("USER FOUND:", user)

            if user.check_password(password):
                print("PASSWORD MATCH ")
                return user
            else:
                print("PASSWORD WRONG ")

        except Student.DoesNotExist:
            print("USER NOT FOUND ")

        return None