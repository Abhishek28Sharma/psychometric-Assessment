import csv
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from assessment.models import Course, CollegeRecommendation
class Command(BaseCommand):
 help='Import recommendations from CSV with Course, College, Rank, Stream/Profile, Note columns.'
 def add_arguments(self,parser): parser.add_argument('csv_file')
 def handle(self,*args,**opts):
  p=Path(opts['csv_file'])
  if not p.exists(): raise CommandError('File not found')
  count=0
  with p.open(encoding='utf-8-sig',newline='') as f:
   reader=csv.DictReader(f)
   required={'Course','College','Rank'}
   if not required.issubset(set(reader.fieldnames or [])): raise CommandError('CSV requires Course, College, Rank columns')
   for row in reader:
    course,_=Course.objects.get_or_create(name=row['Course'].strip())
    CollegeRecommendation.objects.update_or_create(course=course,college_name=row['College'].strip(),rank=int(row['Rank']),defaults={'stream_tag':row.get('Stream/Profile','').strip(),'note':row.get('Note','').strip(),'active':True})
    count+=1
  self.stdout.write(self.style.SUCCESS(f'Imported/updated {count} recommendation rows'))
