import math
import random, re, hashlib
from datetime import timedelta
from django.contrib import messages
from django.shortcuts import render, redirect
from django.http import HttpResponse, HttpResponseForbidden
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.contrib.auth import logout as auth_logout
from .models import Student, OTPRecord, Question, AssessmentAttempt, Response, DimensionScore, CollegeRecommendation, BroadField, Course

OTP_DEV_MODE = True  # Replace with a server-side SMS provider before deployment.
def phone_valid(p): return bool(re.fullmatch(r'\d{10}', p or '')) and not re.fullmatch(r'(\d)\1{9}',p or '') and p not in ('1234567890','9876543210')
def issue_otp(mobile, purpose):
    code = f'{random.randint(0,999999):06d}'
    OTPRecord.objects.create(mobile=mobile, code_hash=hashlib.sha256(code.encode()).hexdigest(), purpose=purpose, expires_at=timezone.now()+timedelta(minutes=5))
    return code if OTP_DEV_MODE else None

def register(request):
    if request.method == 'POST':
        data = {k:request.POST.get(k,'').strip() for k in ['name','father_name','school_name','city','district','state','stream','dob','mobile','alternate_mobile','email']}
        if not phone_valid(data['mobile']): messages.error(request,'Please enter a valid 10-digit mobile number.')
        elif data['alternate_mobile'] and not phone_valid(data['alternate_mobile']): messages.error(request,'Alternate mobile number is invalid.')
        elif Student.objects.filter(mobile=data['mobile']).exists(): messages.error(request,'This mobile number is already registered. Please login.')
        else:
            request.session['pending_student'] = data
            otp_code = issue_otp(data['mobile'],'REGISTER')
            request.session['otp_code'] = otp_code
            request.session['otp_mobile'] = data['mobile']; request.session['otp_purpose']='REGISTER'
            return redirect('verify_otp')
    return render(request,'assessment/register.html')

def verify_otp(request):
    mobile=request.session.get('otp_mobile'); data=request.session.get('pending_student')
    if not mobile or not data: return redirect('register')
    if request.method=='POST':
        code=request.POST.get('otp','').strip(); rec=OTPRecord.objects.filter(mobile=mobile,purpose='REGISTER',verified=False).order_by('-created_at').first()
        if not rec or rec.is_expired() or rec.attempts>=5: messages.error(request,'OTP expired or attempt limit reached. Request a new OTP.')
        else:
            rec.attempts+=1; rec.save()
            if hashlib.sha256(code.encode()).hexdigest()==rec.code_hash:
                rec.verified=True; rec.save();
                from datetime import date
                try: dob=date.fromisoformat(data['dob'])
                except ValueError: messages.error(request,'Invalid date of birth.'); return redirect('register')
                s=Student.objects.create(name=data['name'],father_name=data['father_name'],school_name=data['school_name'],city=data['city'],district=data['district'],state=data['state'],stream=data['stream'],dob=dob,mobile=mobile,alternate_mobile=data['alternate_mobile'],email=data['email'],mobile_verified=True)
                request.session['student_id']=s.id; request.session.pop('pending_student',None); request.session.pop('otp_mobile',None); return redirect('dashboard')
            messages.error(request,'Incorrect OTP.')
    return render(request,'assessment/verify_otp.html',{'mobile':mobile,'otp_code':request.session.get('otp_code')})

def login_view(request):
    if request.method=='POST':
        mobile=request.POST.get('mobile','').strip()
        if not phone_valid(mobile): messages.error(request,'Enter a valid mobile number.')
        elif not Student.objects.filter(mobile=mobile,mobile_verified=True).exists(): messages.error(request,'No verified student account found for this number.')
        else:
            otp_code = issue_otp(mobile,'LOGIN')
            request.session['otp_mobile']=mobile
            request.session['otp_purpose']='LOGIN'
            request.session['otp_code']=otp_code
            return redirect('login_otp')
    return render(request,'assessment/login.html',{'otp_code':request.session.get('otp_code') if request.session.get('otp_purpose')=='LOGIN' else None})

def login_otp(request):
    mobile=request.session.get('otp_mobile')
    if not mobile or request.session.get('otp_purpose')!='LOGIN': return redirect('login')
    if request.method=='POST':
        rec=OTPRecord.objects.filter(mobile=mobile,purpose='LOGIN',verified=False).order_by('-created_at').first(); code=request.POST.get('otp','').strip()
        if rec and not rec.is_expired() and rec.attempts<5:
            rec.attempts+=1; rec.save()
            if hashlib.sha256(code.encode()).hexdigest()==rec.code_hash:
                rec.verified=True; rec.save(); s=Student.objects.get(mobile=mobile); request.session['student_id']=s.id; request.session.pop('otp_mobile',None); request.session.pop('otp_purpose',None); return redirect('dashboard')
        messages.error(request,'Incorrect, expired or unavailable OTP.')
    return render(request,'assessment/verify_otp.html',{'mobile':mobile,'login_mode':True,'otp_code':request.session.get('otp_code')})

def get_student(request):
    sid=request.session.get('student_id')
    return Student.objects.filter(id=sid,mobile_verified=True).first() if sid else None

def dashboard(request):
    s=get_student(request)
    if not s: return redirect('login')
    attempts=s.attempts.order_by('-started_at')
    return render(request,'assessment/dashboard.html',{'student':s,'attempts':attempts})

def assessment(request):
    s=get_student(request)
    if not s: return redirect('login')
    qs=list(Question.objects.filter(active=True,test_type='PSYCHOMETRIC').select_related('dimension').order_by('order'))
    if len(qs)!=40: messages.warning(request,'The administrator has not loaded the complete 40-question assessment yet.')
    groups=[]
    # Group in order by dimension; each dimension is designed to contain five items.
    for dim in dict.fromkeys(q.dimension for q in qs):
        group=[q for q in qs if q.dimension_id==dim.id]
        groups.append({'dimension':dim,'questions':group})
    return render(request,'assessment/test.html',{'student':s,'groups':groups,'question_count':len(qs),'rating_options':[(1,'Strongly disagree'),(2,'Disagree'),(3,'Neutral'),(4,'Agree'),(5,'Strongly agree')]})

@require_POST
def submit_assessment(request):
    s=get_student(request)
    if not s: return redirect('login')
    qs=list(Question.objects.filter(active=True,test_type='PSYCHOMETRIC').select_related('dimension').order_by('order'))
    if len(qs)!=40: return HttpResponse('Assessment currently requires exactly 40 active psychometric questions. Please contact the administrator.',status=400)
    if any(request.POST.get(f'q{q.id}') not in ['1','2','3','4','5'] for q in qs): return HttpResponse('Please answer all 40 questions.',status=400)
    attempt=AssessmentAttempt.objects.create(student=s,test_type='PSYCHOMETRIC')
    sums={}; counts={}
    for q in qs:
        score=int(request.POST[f'q{q.id}']); Response.objects.create(attempt=attempt,question=q,score=score); sums[q.dimension_id]=sums.get(q.dimension_id,0)+score; counts[q.dimension_id]=counts.get(q.dimension_id,0)+1
    for dim_id,total in sums.items():
        n=counts[dim_id]; pct=round((total/(n*5))*100,1); DimensionScore.objects.create(attempt=attempt,dimension_id=dim_id,score=round(total/n,2),score_percent=pct)
    attempt.completed_at=timezone.now(); attempt.save(); request.session['latest_attempt_id']=attempt.id; return redirect('report')

FIELD_DIMENSIONS={
 'Engineering & Technology':['analytical','numerical','practical','spatial'],
 'Medical & Health Sciences':['social','analytical','planning','numerical'],
 'Aviation & Aerospace':['practical','analytical','planning','numerical'],
 'Arts, Design & Creative Industries':['creative','spatial','communication'],
 'Business, Management & Entrepreneurship':['leadership','numerical','communication','planning'],
 'Commerce, Finance & Economics':['numerical','analytical','planning'],
 'Law, Policy & Public Administration':['communication','analytical','leadership','planning'],
 'Humanities, Languages & Social Sciences':['communication','social','creative'],
 'Agriculture & Food Sciences':['practical','analytical','planning','numerical'],
 'Education & Teaching':['communication','social','planning'],
 'Hospitality, Tourism & Event Management':['communication','leadership','practical'],
 'Media, Journalism & Communication':['communication','creative','spatial','leadership'],
 'Computer Science, IT & Data':['analytical','numerical','practical'],
 'Sports, Fitness & Performance':['practical','planning','leadership'],
 'Defence & Public Safety':['planning','practical','leadership','analytical'],
 'Environment, Sustainability & Wildlife':['practical','analytical','social'],
 'Architecture & Built Environment':['spatial','creative','analytical','practical'],
 'Psychology & Human Behaviour':['social','communication','analytical'],
 'Research & Scientific Exploration':['analytical','numerical','practical'],
}

def latest_completed_attempt(s):
    return s.attempts.filter(test_type='PSYCHOMETRIC',completed_at__isnull=False).order_by('-completed_at').first()

def report(request):
    s=get_student(request)
    if not s: return redirect('login')
    aid=request.session.get('latest_attempt_id'); attempt=AssessmentAttempt.objects.filter(id=aid,student=s).first() if aid else latest_completed_attempt(s)
    if not attempt: return redirect('dashboard')
    scores=list(attempt.dimension_scores.select_related('dimension').order_by('-score_percent'))
    score_by_slug={sc.dimension.slug:sc.score_percent for sc in scores}
    fields=[]
    dimension_names={sc.dimension.slug:sc.dimension.name for sc in scores}
    for name,slugs in FIELD_DIMENSIONS.items():
        avg=sum(score_by_slug.get(slug,0) for slug in slugs)/len(slugs)
        mapped=[{'name':dimension_names.get(slug,slug),'score':score_by_slug.get(slug,0)} for slug in slugs]
        mapped.sort(key=lambda x:x['score'],reverse=True)
        fields.append({'name':name,'score':round(avg,1),'dimension_slugs':slugs,'drivers':mapped[:2]})
    fields.sort(key=lambda x:x['score'],reverse=True)
    for item in fields:
        bf,_=BroadField.objects.get_or_create(name=item['name'])
        item['id']=bf.id
        item['course_count']=bf.courses.filter(active=True).count()
    # Build an accessible, server-rendered radar SVG from the eight profile scores.
    ordered=list(reversed(scores))
    center=150; radius=105; chart_axes=[]; points=[]
    for i,sc in enumerate(ordered):
        angle=(-math.pi/2)+(2*math.pi*i/len(ordered))
        ax=center+radius*math.cos(angle); ay=center+radius*math.sin(angle)
        rr=radius*(float(sc.score_percent)/100)
        px=center+rr*math.cos(angle); py=center+rr*math.sin(angle)
        chart_axes.append({'x':round(ax,2),'y':round(ay,2),'lx':round(center+radius*1.23*math.cos(angle),2),'ly':round(center+radius*1.23*math.sin(angle),2),'label':sc.dimension.name,'score':sc.score_percent})
        points.append(f'{px:.2f},{py:.2f}')
    radar_polygon=' '.join(points)
    radar_axes=chart_axes
    courses=Course.objects.filter(active=True).select_related('broad_field').order_by('name')
    return render(request,'assessment/report.html',{'student':s,'attempt':attempt,'scores':scores,'fields':fields,'courses':courses,'radar_polygon':radar_polygon,'radar_axes':radar_axes})

def field_courses(request, field_id):
    s=get_student(request)
    if not s:return redirect('login')
    field=BroadField.objects.filter(id=field_id,active=True).first()
    if not field:return HttpResponse('Field not found',status=404)
    courses=field.courses.filter(active=True).order_by('name')
    # Include stream-compatible course entries; ALL is always eligible for display.
    stream=s.stream
    courses=[c for c in courses if not c.stream_tags or 'ALL' in [x.strip().upper() for x in c.stream_tags.split(',')] or stream in [x.strip().upper() for x in c.stream_tags.split(',')]]
    return render(request,'assessment/field_courses.html',{'student':s,'field':field,'courses':courses})

def course_colleges(request, course_id):
    s=get_student(request)
    if not s:return redirect('login')
    course=Course.objects.filter(id=course_id,active=True).select_related('broad_field').first()
    if not course:return HttpResponse('Course not found',status=404)
    recs=course.recommendations.filter(active=True).order_by('rank','college_name')
    return render(request,'assessment/course_colleges.html',{'student':s,'course':course,'recs':recs})

from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_http_methods
import csv, io
@staff_member_required
@require_http_methods(['GET','POST'])
def recommendation_upload(request):
    if request.method=='POST':
        f=request.FILES.get('file')
        if not f: messages.error(request,'Choose a CSV or XLSX file.');return redirect('recommendation_upload')
        try:
            if f.name.lower().endswith('.xlsx'):
                from openpyxl import load_workbook
                wb=load_workbook(f,data_only=True,read_only=True); rows=list(wb.active.iter_rows(values_only=True)); headers=[str(x).strip() if x is not None else '' for x in rows[0]]; data=rows[1:]
            elif f.name.lower().endswith('.csv'):
                text=f.read().decode('utf-8-sig'); reader=csv.reader(io.StringIO(text)); rows=list(reader); headers=[str(x).strip() for x in rows[0]];data=rows[1:]
            else: raise ValueError('Upload a CSV or XLSX file.')
            idx={h.lower():i for i,h in enumerate(headers)}
            required=['broad field','course','college','rank']
            if not all(x in idx for x in required):raise ValueError('Required columns: Broad Field, Course, College, Rank.')
            count=0
            for row in data:
                if not row or not row[idx['course']] or not row[idx['college']]:continue
                val=lambda key: str(row[idx[key]]).strip() if key in idx and idx[key]<len(row) and row[idx[key]] is not None else ''
                field,_=BroadField.objects.get_or_create(name=val('broad field') or 'Other / Unclassified')
                course,_=Course.objects.get_or_create(name=val('course'),defaults={'broad_field':field,'stream_tags':val('stream/profile'),'eligibility_notes':val('eligibility notes')})
                course.broad_field=field
                if val('stream/profile'):course.stream_tags=val('stream/profile')
                course.save()
                CollegeRecommendation.objects.update_or_create(course=course,college_name=val('college'),rank=int(float(val('rank'))),defaults={'stream_tag':val('stream/profile'),'note':val('note'),'city':val('city'),'state':val('state'),'sample_data':False,'active':True})
                count+=1
            messages.success(request,f'Imported/updated {count} recommendation rows.')
        except Exception as exc:messages.error(request,f'Import failed: {exc}')
        return redirect('recommendation_upload')
    return render(request,'assessment/recommendation_upload.html')

def logout_view(request):
    request.session.flush(); return redirect('login')
