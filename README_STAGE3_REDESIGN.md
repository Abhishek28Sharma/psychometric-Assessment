# BFGI Career Assessment — Redesigned Stage 3

This version revises the 40-item core profile and broader field/course/college journey.

## Install in a new folder
1. Back up your current project/database.
2. Extract the ZIP.
3. Create/activate venv and install requirements.
4. Run `python manage.py migrate`
5. Run `python manage.py seed_assessment`
6. Optional demo catalogue: `python manage.py seed_demo_catalogue`
7. Create admin if needed: `python manage.py createsuperuser`
8. Run `python manage.py runserver`

The demo catalogue contains **fictional institutions and fictional ranks**, intended only to test navigation and report UX. Remove these records before live use. It is not a ranking of real colleges.

## Imports
Use the Super Admin/staff upload page `/admin/recommendation-upload/` and the workbook `recommendation_upload_template_stage3.xlsx`. CSV/XLSX columns:
Broad Field, Course, College, Rank, Stream/Profile, Eligibility Notes, City, State, Note.

## Test design
Core test: 40 self-report/exploratory statements, 8 sections with 5 items each. It is not a validated psychometric instrument or objective aptitude test. Use results as exploratory guidance and pilot/review professionally before operational decisions.
