from django.db import models
from django.contrib.auth.models import User

# ==========================================
# DATABASE MODELS
# ==========================================

class StudentProfile(models.Model):
    """
    Stores user's coding profiles, branch, and overall readiness analytics.
    One-to-One linked to Django's built-in User model.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    branch = models.CharField(max_length=100, blank=True, null=True)
    
    # Kaggle Dataset Profile Fields
    cgpa = models.FloatField(default=0.0)
    internships = models.IntegerField(default=0)
    projects = models.IntegerField(default=0)
    certifications = models.IntegerField(default=0)
    
    # Global analytics updated after every test
    readiness_score = models.IntegerField(default=0)
    tests_attempted = models.IntegerField(default=0)
    average_accuracy = models.FloatField(default=0.0)
    
    # K-Means ML Clustering Tracking
    current_cluster = models.IntegerField(default=-1)
    previous_cluster = models.IntegerField(default=-1)

    def __str__(self):
        return f"{self.user.username}'s Profile"

class TestSession(models.Model):
    """
    Represents a full assessment session consisting of Aptitude and Technical sections.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='test_sessions')
    
    # Aptitude Scores
    aptitude_score = models.IntegerField(default=0) # Quantitative
    logical_score = models.IntegerField(default=0)
    verbal_score = models.IntegerField(default=0)
    
    # Technical Scores
    dbms_score = models.IntegerField(default=0)
    os_score = models.IntegerField(default=0)
    cn_score = models.IntegerField(default=0)
    oops_score = models.IntegerField(default=0)
    coding_score = models.IntegerField(default=0)
    
    # Test Metadata
    accuracy = models.FloatField(default=0.0)
    test_date = models.DateTimeField(auto_now_add=True)
    
    # Tracking state
    is_completed = models.BooleanField(default=False)
    aptitude_completed = models.BooleanField(default=False)
    technical_completed = models.BooleanField(default=False)

    def __str__(self):
        status = "Completed" if self.is_completed else "In Progress"
        return f"{self.user.username} - {status} ({self.test_date.strftime('%Y-%m-%d')})"

