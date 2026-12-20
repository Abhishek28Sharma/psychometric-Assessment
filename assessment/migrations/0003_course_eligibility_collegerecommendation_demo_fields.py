from django.db import migrations, models
class Migration(migrations.Migration):
 dependencies=[('assessment','0002_broadfield_course_broad_field')]
 operations=[
  migrations.AddField(model_name='course',name='eligibility_notes',field=models.TextField(blank=True)),
  migrations.AddField(model_name='collegerecommendation',name='city',field=models.CharField(blank=True,max_length=100)),
  migrations.AddField(model_name='collegerecommendation',name='state',field=models.CharField(blank=True,max_length=100)),
  migrations.AddField(model_name='collegerecommendation',name='sample_data',field=models.BooleanField(default=False,help_text='Marks generated demo data, not real institutional ranking')),
 ]
