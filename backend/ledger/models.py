from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models

DEFAULT_CATEGORIES = frozenset([
    'Топливо', 'Корма', 'Удобрения и семена', 'Коммунальные услуги',
    'Техника и ремонт', 'Аренда', 'Заработная плата', 'Прочее',
])

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    def __str__(self): return self.name

class Supplier(models.Model):
    name = models.CharField(max_length=160)
    inn = models.CharField(max_length=12, blank=True)
    contact = models.CharField(max_length=160, blank=True)
    phone = models.CharField(max_length=160, blank=True)
    email = models.EmailField(max_length=160, blank=True)
    def __str__(self): return self.name

class Profile(models.Model):
    name = models.CharField(max_length=160, blank=True)
    position = models.CharField(max_length=160, blank=True)
    email = models.EmailField(max_length=160, blank=True)
    phone = models.CharField(max_length=160, blank=True)
    company = models.CharField(max_length=160, blank=True)
    industry = models.CharField(max_length=160, blank=True)
    address = models.CharField(max_length=250, blank=True)
    inn = models.CharField(max_length=12, blank=True)

class Expense(models.Model):
    class Frequency(models.TextChoices):
        MONTHLY = 'monthly', 'Каждый месяц'
        QUARTERLY = 'quarterly', 'Каждый квартал'
        YEARLY = 'yearly', 'Каждый год'
    name = models.CharField(max_length=160)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='expenses')
    supplier_ref = models.ForeignKey(Supplier, null=True, blank=True, on_delete=models.PROTECT, related_name='expenses')
    supplier_name = models.CharField(max_length=160, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    frequency = models.CharField(max_length=10, choices=Frequency.choices)
    next_date = models.DateField()
    active = models.BooleanField(default=True)
    note = models.CharField(max_length=500, blank=True)
    work_stage = models.CharField(max_length=50, default='Общехозяйственные')
    allocation = models.CharField(max_length=160, default='Общехозяйственные')
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    documents_received = models.BooleanField(default=False)
    def __str__(self): return self.name

class Payment(models.Model):
    expense = models.ForeignKey(Expense, null=True, on_delete=models.SET_NULL, related_name='payments')
    expense_name = models.CharField(max_length=160)
    category_name = models.CharField(max_length=100)
    supplier_ref = models.ForeignKey(Supplier, null=True, blank=True, on_delete=models.SET_NULL, related_name='payments')
    supplier_name = models.CharField(max_length=160, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    date = models.DateField()
    work_stage = models.CharField(max_length=50)
    allocation = models.CharField(max_length=160)
    documents_received = models.BooleanField(default=False)
    cycle_date = models.DateField()
    cycle_planned = models.DecimalField(max_digits=12, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
