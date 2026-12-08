from django.contrib import admin
from .models import Category, Supplier, Profile, Expense, Payment

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('name','category','amount','frequency','next_date','active')
    list_filter = ('category','active','work_stage')
    search_fields = ('name','supplier_name','allocation')

admin.site.register([Category, Supplier, Profile, Payment])
