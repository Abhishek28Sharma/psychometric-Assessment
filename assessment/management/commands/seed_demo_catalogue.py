import csv
from pathlib import Path
from django.core.management.base import BaseCommand
from assessment.models import BroadField, Course, CollegeRecommendation
class Command(BaseCommand):
 help='Load the bundled fictional demo course/college catalogue. Not real rankings.'
 def handle(self,*args,**kwargs):
  path=Path(__file__).resolve().parents[3]/'sample_college_catalogue.csv'
  if not path.exists(): self.stderr.write('Catalogue CSV not found: '+str(path)); return
  n=0
  with path.open(encoding='utf-8-sig',newline='') as f:
   for row in csv.DictReader(f):
    field,_=BroadField.objects.get_or_create(name=row['Broad Field'])
    course,_=Course.objects.get_or_create(name=row['Course'],defaults={'broad_field':field,'stream_tags':row['Stream/Profile'],'eligibility_notes':row['Eligibility Notes']})
    course.broad_field=field; course.stream_tags=row['Stream/Profile']; course.eligibility_notes=row['Eligibility Notes']; course.save()
    rec,_=CollegeRecommendation.objects.update_or_create(course=course,rank=int(row['Rank']),college_name=row['College'],defaults={'stream_tag':row['Stream/Profile'],'note':row['Note'],'city':row['City'],'state':row['State'],'sample_data':True,'active':True})
    n+=1
  self.stdout.write(self.style.SUCCESS(f'Loaded {n} fictional sample recommendation rows. Clearly marked as sample data.'))
