import calendar
from datetime import date
from django.db import transaction
from rest_framework.exceptions import ValidationError
from .models import Expense, Payment

def advance_date(value, frequency):
    add = {'monthly': 1, 'quarterly': 3, 'yearly': 12}[frequency]
    index = value.year * 12 + value.month - 1 + add
    year, month0 = divmod(index, 12)
    return date(year, month0 + 1, min(value.day, calendar.monthrange(year, month0 + 1)[1]))

@transaction.atomic
def record_payment(expense_id, amount, payment_date, documents_received):
    try:
        expense = Expense.objects.select_for_update().get(pk=expense_id)
    except Expense.DoesNotExist:
        from rest_framework.exceptions import NotFound
        raise NotFound('Расход не найден.')
    if not expense.active:
        raise ValidationError('Нельзя оплатить приостановленный расход.')
    payment = Payment.objects.create(expense=expense, expense_name=expense.name, category_name=expense.category.name, supplier_ref=expense.supplier_ref, supplier_name=expense.supplier_name, amount=amount, date=payment_date, work_stage=expense.work_stage, allocation=expense.allocation, documents_received=documents_received, cycle_date=expense.next_date, cycle_planned=expense.amount)
    expense.paid_amount += amount
    expense.documents_received = expense.documents_received or documents_received
    if expense.paid_amount >= expense.amount:
        expense.next_date = advance_date(expense.next_date, expense.frequency)
        expense.paid_amount = 0
        expense.documents_received = False
    expense.save(update_fields=['paid_amount','next_date','documents_received'])
    return payment

@transaction.atomic
def remove_latest_payment(payment_id):
    try:
        payment = Payment.objects.select_related('expense').get(pk=payment_id)
    except Payment.DoesNotExist:
        from rest_framework.exceptions import NotFound
        raise NotFound('Платёж не найден.')
    if payment.expense_id is None:
        raise ValidationError('Расход удалён; автоматический откат оплаты невозможен.')
    expense = Expense.objects.select_for_update().get(pk=payment.expense_id)
    if Payment.objects.filter(expense=expense).order_by('-id').first().pk != payment.pk:
        raise ValidationError('Можно удалить только последнюю оплату расхода.')
    if expense.next_date != payment.cycle_date and not (expense.paid_amount == 0 and expense.next_date == advance_date(payment.cycle_date, expense.frequency)):
        raise ValidationError('Дата или периодичность изменились; автоматический откат невозможен.')
    rest = Payment.objects.filter(expense=expense,cycle_date=payment.cycle_date).exclude(pk=payment.pk)
    expense.next_date = payment.cycle_date
    expense.paid_amount = sum((p.amount for p in rest), 0)
    expense.documents_received = rest.filter(documents_received=True).exists()
    expense.save(update_fields=['next_date','paid_amount','documents_received'])
    payment.delete()
