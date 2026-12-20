from django.db import models
from django.utils import timezone

class Student(models.Model):
    STREAM_CHOICES = [('SCIENCE','Science'),('COMMERCE','Commerce'),('HUMANITIES','Humanities/Arts'),('OTHER','Other')]
    name = models.CharField(max_length=150)
    father_name = models.CharField(max_length=150)
    school_name = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    stream = models.CharField(max_length=20, choices=STREAM_CHOICES)
    dob = models.DateField()
    mobile = models.CharField(max_length=10, unique=True)
    alternate_mobile = models.CharField(max_length=10, blank=True)
    email = models.EmailField()
    mobile_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f'{self.name} ({self.mobile})'

class OTPRecord(models.Model):
    mobile = models.CharField(max_length=10, db_index=True)
    code_hash = models.CharField(max_length=128)
    purpose = models.CharField(max_length=20, choices=[('REGISTER','Register'),('LOGIN','Login')])
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)
    verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    def is_expired(self): return timezone.now() > self.expires_at

class Dimension(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    def __str__(self): return self.name

class Question(models.Model):
    text = models.TextField()
    dimension = models.ForeignKey(Dimension, on_delete=models.PROTECT)
    order = models.PositiveSmallIntegerField(default=1)
    active = models.BooleanField(default=True)
    test_type = models.CharField(max_length=30, default='PSYCHOMETRIC')
    stream = models.CharField(max_length=20, blank=True, help_text='Optional stream tag for stream-specific questions')
    def __str__(self): return f'{self.order}. {self.text[:80]}'

class AssessmentAttempt(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attempts')
    test_type = models.CharField(max_length=30, default='PSYCHOMETRIC')
    stream = models.CharField(max_length=20, blank=True)
    started_at = models.DateTimeField(default=timezone.now)
    completed_at = models.DateTimeField(null=True, blank=True)
    def __str__(self): return f'{self.student} — {self.test_type}'

class Response(models.Model):
    attempt = models.ForeignKey(AssessmentAttempt, on_delete=models.CASCADE, related_name='responses')
    question = models.ForeignKey(Question, on_delete=models.PROTECT)
    score = models.PositiveSmallIntegerField(choices=[(1,'Strongly disagree'),(2,'Disagree'),(3,'Neutral'),(4,'Agree'),(5,'Strongly agree')])
    class Meta: unique_together = ('attempt','question')

class DimensionScore(models.Model):
    attempt = models.ForeignKey(AssessmentAttempt, on_delete=models.CASCADE, related_name='dimension_scores')
    dimension = models.ForeignKey(Dimension, on_delete=models.PROTECT)
    score = models.FloatField(default=0)
    score_percent = models.FloatField(default=0)
    class Meta: unique_together = ('attempt','dimension')

class BroadField(models.Model):
    name = models.CharField(max_length=160, unique=True)
    description = models.TextField(blank=True)
    active = models.BooleanField(default=True)
    def __str__(self): return self.name

class Course(models.Model):
    name = models.CharField(max_length=200, unique=True)
    broad_field = models.ForeignKey(BroadField, on_delete=models.SET_NULL, null=True, blank=True, related_name='courses')
    category = models.CharField(max_length=100, blank=True)
    stream_tags = models.CharField(max_length=200, blank=True, help_text='Comma-separated eligible school streams: SCIENCE, COMMERCE, HUMANITIES, OTHER or ALL')
    eligibility_notes = models.TextField(blank=True)
    active = models.BooleanField(default=True)
    def __str__(self): return self.name

class CollegeRecommendation(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='recommendations')
    college_name = models.CharField(max_length=250)
    rank = models.PositiveSmallIntegerField(default=1)
    stream_tag = models.CharField(max_length=50, blank=True)
    profile_tags = models.CharField(max_length=300, blank=True, help_text='Comma-separated tags/dimensions')
    note = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    sample_data = models.BooleanField(default=False, help_text='Marks generated demo data, not real institutional ranking')
    active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: ordering = ['course','rank','college_name']
    def __str__(self): return f'{self.course} #{self.rank}: {self.college_name}'
