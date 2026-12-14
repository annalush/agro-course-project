import django.core.validators
import decimal
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='Category',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name='Profile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(blank=True, max_length=160)),
                ('position', models.CharField(blank=True, max_length=160)),
                ('email', models.EmailField(blank=True, max_length=160)),
                ('phone', models.CharField(blank=True, max_length=160)),
                ('company', models.CharField(blank=True, max_length=160)),
                ('industry', models.CharField(blank=True, max_length=160)),
                ('address', models.CharField(blank=True, max_length=250)),
                ('inn', models.CharField(blank=True, max_length=12)),
            ],
        ),
        migrations.CreateModel(
            name='Supplier',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=160)),
                ('inn', models.CharField(blank=True, max_length=12)),
                ('contact', models.CharField(blank=True, max_length=160)),
                ('phone', models.CharField(blank=True, max_length=160)),
                ('email', models.EmailField(blank=True, max_length=160)),
            ],
        ),
        migrations.CreateModel(
            name='Expense',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=160)),
                ('supplier_name', models.CharField(blank=True, max_length=160)),
                ('amount', models.DecimalField(decimal_places=2, max_digits=12, validators=[django.core.validators.MinValueValidator(decimal.Decimal('0.01'))])),
                ('frequency', models.CharField(choices=[('monthly', 'Каждый месяц'), ('quarterly', 'Каждый квартал'), ('yearly', 'Каждый год')], max_length=10)),
                ('next_date', models.DateField()),
                ('active', models.BooleanField(default=True)),
                ('note', models.CharField(blank=True, max_length=500)),
                ('work_stage', models.CharField(default='Общехозяйственные', max_length=50)),
                ('allocation', models.CharField(default='Общехозяйственные', max_length=160)),
                ('paid_amount', models.DecimalField(decimal_places=2, default=0, max_digits=12)),
                ('documents_received', models.BooleanField(default=False)),
                ('category', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='expenses', to='ledger.category')),
                ('supplier_ref', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name='expenses', to='ledger.supplier')),
            ],
        ),
        migrations.CreateModel(
            name='Payment',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('expense_name', models.CharField(max_length=160)),
                ('category_name', models.CharField(max_length=100)),
                ('supplier_name', models.CharField(blank=True, max_length=160)),
                ('amount', models.DecimalField(decimal_places=2, max_digits=12, validators=[django.core.validators.MinValueValidator(decimal.Decimal('0.01'))])),
                ('date', models.DateField()),
                ('work_stage', models.CharField(max_length=50)),
                ('allocation', models.CharField(max_length=160)),
                ('documents_received', models.BooleanField(default=False)),
                ('cycle_date', models.DateField()),
                ('cycle_planned', models.DecimalField(decimal_places=2, max_digits=12)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('expense', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='payments', to='ledger.expense')),
                ('supplier_ref', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='payments', to='ledger.supplier')),
            ],
        ),
    ]
