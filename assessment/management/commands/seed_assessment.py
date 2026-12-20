from django.core.management.base import BaseCommand
from assessment.models import Dimension, Question
DIMENSIONS=[
 ('Analytical & Problem-Solving','analytical','Evidence, patterns, investigation and solving complex problems.'),
 ('Numerical & Data Orientation','numerical','Interest in quantities, data, comparisons and numerical information.'),
 ('Language & Communication','communication','Interest in reading, writing, explanation, discussion and languages.'),
 ('Visual & Spatial Orientation','spatial','Visualising, design, spatial ideas and understanding images or layouts.'),
 ('Creative & Innovative Orientation','creative','Generating ideas, experimenting and creating original work.'),
 ('Social & Empathy Orientation','social','Helping, listening, understanding people and collaborative service.'),
 ('Leadership & Enterprise Orientation','leadership','Initiative, organising, influencing and taking responsibility.'),
 ('Practical, Nature & Technical Orientation','practical','Hands-on activity, systems, tools, nature and practical exploration.')
]
QUESTIONS={
'analytical':['I enjoy investigating why something works the way it does.','I like identifying patterns or connections in information.','I prefer to consider evidence before deciding what I think.','I enjoy solving problems that have more than one possible solution.','I like exploring how ideas, systems or processes relate to each other.'],
'numerical':['I enjoy interpreting tables, graphs or numerical information.','I like comparing quantities, costs or percentages to make a decision.','I am curious about how data can reveal trends or patterns.','I enjoy tasks that involve calculations or numerical reasoning.','I like using numbers to support a practical decision.'],
'communication':['I enjoy explaining a topic so that another person understands it.','I like writing, presenting, debating or discussing ideas.','I enjoy reading about topics that interest me.','I like learning how language can be used to communicate clearly.','I am comfortable adapting my explanation to different audiences.'],
'spatial':['I enjoy sketching, arranging or imagining how objects fit together.','I can find visual diagrams or maps interesting to interpret.','I enjoy noticing visual details, shapes, layouts or design elements.','I like imagining how a space or object might look from another angle.','I enjoy tasks involving visual planning, design or construction.'],
'creative':['I enjoy coming up with several different ideas for the same task.','I like making, designing or improving something original.','I enjoy creative activities such as art, music, storytelling or media.','I like experimenting rather than always following a single method.','I enjoy assignments that allow me to choose my own approach.'],
'social':['I enjoy helping someone understand a challenge they are facing.','I am interested in why people think, feel or behave differently.','I enjoy collaborating and exchanging ideas with a group.','I find meaning in activities that support people or communities.','I try to listen carefully when someone shares a concern or idea.'],
'leadership':['I enjoy taking initiative when a group needs to get started.','I like organising people, tasks or resources toward a goal.','I am willing to make a decision and take responsibility for it.','I enjoy presenting ideas and persuading others with reasons.','I like planning an activity and helping it move forward.'],
'practical':['I enjoy learning by trying a task rather than only reading about it.','I am curious about how tools, machines, devices or systems work.','I enjoy troubleshooting practical problems.','I like activities involving nature, living things or the environment.','I enjoy building, repairing, operating or working with tangible materials.']}
class Command(BaseCommand):
 help='Seed the redesigned 40-item BFGI exploratory career profile (not a validated diagnostic instrument).'
 def handle(self,*args,**kwargs):
  dims={}
  for name,slug,description in DIMENSIONS:
   d,_=Dimension.objects.get_or_create(slug=slug,defaults={'name':name,'description':description})
   d.name=name; d.description=description; d.save(); dims[slug]=d
  order=0
  for slug,items in QUESTIONS.items():
   for txt in items:
    order+=1
    q,_=Question.objects.get_or_create(text=txt,defaults={'dimension':dims[slug],'order':order,'test_type':'PSYCHOMETRIC','active':True})
    q.dimension=dims[slug]; q.order=order; q.test_type='PSYCHOMETRIC'; q.active=True; q.save()
  self.stdout.write(self.style.SUCCESS(f'Seeded/reconciled {order} redesigned questions across 8 sections.'))
