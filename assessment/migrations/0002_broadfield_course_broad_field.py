from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies=[('assessment','0001_initial')]
    operations=[
        migrations.CreateModel(name='BroadField',fields=[('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),('name',models.CharField(max_length=160,unique=True)),('description',models.TextField(blank=True)),('active',models.BooleanField(default=True))]),
        migrations.AddField(model_name='course',name='broad_field',field=models.ForeignKey(blank=True,null=True,on_delete=django.db.models.deletion.SET_NULL,related_name='courses',to='assessment.broadfield')),
        migrations.AlterField(model_name='course',name='stream_tags',field=models.CharField(blank=True,help_text='Comma-separated eligible school streams: SCIENCE, COMMERCE, HUMANITIES, OTHER or ALL',max_length=200)),
    ]
