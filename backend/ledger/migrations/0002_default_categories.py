from django.db import migrations

def seed_categories(apps, schema_editor):
    Category = apps.get_model('ledger', 'Category')
    for name in ['Топливо','Корма','Удобрения и семена','Коммунальные услуги','Техника и ремонт','Аренда','Заработная плата','Прочее']:
        Category.objects.get_or_create(name=name)

class Migration(migrations.Migration):
    dependencies = [('ledger','0001_initial')]
    operations = [migrations.RunPython(seed_categories, migrations.RunPython.noop)]
