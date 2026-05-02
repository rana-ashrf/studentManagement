from django import forms
from .models import Student,AdminUser,Lesson,Course
from django.contrib.auth.forms import UserCreationForm


class StudentRegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = Student
        fields = [
            'username',
            'email',
            'joining_date',
            'profile_photo',
            'password1',
            'password2'
        ]

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if Student.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already exists")
        return email


class StudentUpdateForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'username',
            'email',
            'joining_date',
            'profile_photo',
            'resume',
            'linkedin',
            'github',
            'location',
            'bio'
        ]

        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'joining_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'profile_photo': forms.FileInput(attrs={'class': 'form-control'}),
            'resume': forms.FileInput(attrs={'class': 'form-control'}),

            'linkedin': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'LinkedIn URL'
            }),
            'github': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'GitHub URL'
            }),

            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Location (optional)'
            }),

            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Bio (optional)',
                'rows': 3
            }),
        }


class AdminRegisterForm(forms.ModelForm):
    email = forms.EmailField(
        required=True,
        error_messages={
            'required': 'Email is required',
            'invalid': 'Enter a valid email address'
        },
        widget=forms.EmailInput(attrs={
            'placeholder': 'Enter your email',
            'class': 'form-control'
        })
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter password',
            'class': 'form-control'
        }),
        error_messages={
            'required': 'Password is required'
        }
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Confirm password',
            'class': 'form-control'
        }),
        error_messages={
            'required': 'Confirm password is required'
        }
    )

    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter username',
            'class': 'form-control'
        }),
        error_messages={
            'required': 'Username is required'
        }
    )

    class Meta:
        model = AdminUser
        fields = ['username', 'email', 'password']

    def clean_email(self):
        email = self.cleaned_data.get('email')

        # Check valid format
        if not email:
            raise forms.ValidationError("Email is required")

        # Check duplicate email
        if AdminUser.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered")

        return email

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password:
            if password != confirm_password:
                self.add_error('confirm_password', "Passwords do not match")

        return cleaned_data


class AdminLoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)


# ADMIN STUDENT MANAGEMENT FORM
class AdminStudentUpdateForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'username',
            'email',
            'joining_date',
            'profile_photo',
            'resume',
            'linkedin',
            'github',
            'location',
            'bio',
            
            'is_blocked',
        ]

        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'joining_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'profile_photo': forms.FileInput(attrs={'class': 'form-control'}),
            'resume': forms.FileInput(attrs={'class': 'form-control'}),

            'linkedin': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'LinkedIn URL'
            }),

            'github': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'GitHub URL'
            }),

            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Location'
            }),

            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),

            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),

            'is_blocked': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }




class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = [
            'title',
            'category',
            'description',
            'instructor',
            'duration',
            'level',
            'thumbnail',
            'status'
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter course title'
            }),

            'category': forms.Select(attrs={
                'class': 'form-select'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter course description'
            }),

            'instructor': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Instructor name'
            }),

            'duration': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 8 Weeks'
            }),

            'level': forms.Select(attrs={
                'class': 'form-select'
            }),

            'thumbnail': forms.FileInput(attrs={
                'class': 'form-control'
            }),

            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
        }



class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['course', 'title', 'description', 'duration', 'order', 'status']

        widgets = {
            'course': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'duration': forms.TextInput(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }