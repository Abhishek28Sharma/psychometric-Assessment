from django.contrib import admin
from .models import Student, OTPRecord, Dimension, Question, AssessmentAttempt, Response, DimensionScore, Course, CollegeRecommendation, BroadField
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin): list_display=('name','mobile','school_name','district','state','stream','mobile_verified','created_at'); search_fields=('name','mobile','email','school_name'); list_filter=('state','district','stream','mobile_verified')
admin.site.register(OTPRecord)
@admin.register(Dimension)
class DimensionAdmin(admin.ModelAdmin): list_display=('name','slug')
@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin): list_display=('order','dimension','test_type','stream','active'); list_filter=('test_type','stream','dimension','active'); ordering=('test_type','order')
@admin.register(AssessmentAttempt)
class AttemptAdmin(admin.ModelAdmin): list_display=('student','test_type','stream','started_at','completed_at')
admin.site.register(Response); admin.site.register(DimensionScore)
@admin.register(Course)
class CourseAdmin(admin.ModelAdmin): list_display=('name','category','stream_tags','eligibility_notes','active'); search_fields=('name',)
@admin.register(CollegeRecommendation)
class RecommendationAdmin(admin.ModelAdmin): list_display=('course','college_name','rank','stream_tag','city','state','sample_data','active'); list_filter=('course','stream_tag','sample_data','active'); search_fields=('college_name','course__name')

admin.site.register(BroadField)
