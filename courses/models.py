from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid
from django.core.validators import MinValueValidator

class User(AbstractUser):
    Role_CHOICES = (
        ('student', 'Student'),     
        ('instructor', 'Instructor'),
        ('admin', 'Admin'),
    )
    role = models.CharField(max_length=20, choices=Role_CHOICES, default='student')
    def __str__(self):
        return f"{self.username} ({self.role})"

class Course(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)  # PostgreSQL UUID
    title = models.CharField(max_length=100)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=8, decimal_places=2, validators=[MinValueValidator(0)]
    )
    category = models.CharField(max_length=50)
    instructor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='courses',
        limit_choices_to={'role': 'instructor'}
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    
class Lesson(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name='lessons'
    )
    title = models.CharField(max_length=100)
    content = models.TextField(blank=True, null=True)
    video_url = models.URLField(blank=True, null=True)
    resources = models.JSONField(
        default=list,
        blank=True,
        help_text="Optional list of resource links like PDFs, docs, etc."
    )
    order = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.title} ({self.course.title})"

    class Meta:
        ordering = ['order']  # Ensures lessons are always ordered
    
class Enrollment(models.Model):
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={'role': 'student'},
        related_name='enrollments'
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'course')
