from decimal import Decimal
from rest_framework import serializers
from .models import Category, Supplier, Profile, Expense, Payment

STAGES = ['Общехозяйственные', 'Посевная', 'Уход и обработка', 'Уборочная', 'Ремонт техники', 'Хранение']

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ('id', 'name')
    def validate_name(self, value):
        value = value.strip()
        if not value or value.casefold() == 'все категории':
            raise serializers.ValidationError('Укажите название категории.')
        if Category.objects.filter(name__iexact=value).exists():
            raise serializers.ValidationError('Такая категория уже существует.')
        return value

class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = ('id', 'name', 'inn', 'contact', 'phone', 'email')
    def validate_inn(self, value):
        if value and (not value.isdigit() or len(value) not in (10, 12)):
            raise serializers.ValidationError('ИНН должен содержать 10 или 12 цифр.')
        return value

class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ('name','position','email','phone','company','industry','address','inn')
    def validate_inn(self, value):
        if value and (not value.isdigit() or len(value) not in (10, 12)):
            raise serializers.ValidationError('ИНН должен содержать 10 или 12 цифр.')
        return value

class ExpenseSerializer(serializers.ModelSerializer):
    category = serializers.SlugRelatedField(slug_field='name', queryset=Category.objects.all())
    supplier = serializers.CharField(source='supplier_name', required=False, allow_blank=True, max_length=160)
    supplierId = serializers.PrimaryKeyRelatedField(source='supplier_ref', queryset=Supplier.objects.all(), allow_null=True, required=False)
    nextDate = serializers.DateField(source='next_date')
    workStage = serializers.ChoiceField(source='work_stage', choices=STAGES, required=False)
    paidAmount = serializers.DecimalField(source='paid_amount', max_digits=12, decimal_places=2, read_only=True)
    documentsReceived = serializers.BooleanField(source='documents_received', required=False)
    class Meta:
        model = Expense
        fields = ('id','name','category','supplier','supplierId','amount','frequency','nextDate','active','note','workStage','allocation','paidAmount','documentsReceived')
    def validate(self, attrs):
        current = self.instance
        if current and current.paid_amount > 0:
            if attrs.get('next_date',current.next_date) != current.next_date or attrs.get('frequency',current.frequency) != current.frequency or attrs.get('amount',current.amount) <= current.paid_amount:
                raise serializers.ValidationError('При частичной оплате нельзя менять дату или периодичность; сумма должна превышать уже оплаченную.')
        supplier = attrs.get('supplier_ref')
        if supplier:
            attrs['supplier_name'] = supplier.name
        return attrs

class PaymentSerializer(serializers.ModelSerializer):
    expenseId = serializers.IntegerField(source='expense_id', read_only=True, allow_null=True)
    expenseName = serializers.CharField(source='expense_name', read_only=True)
    category = serializers.CharField(source='category_name', read_only=True)
    supplier = serializers.CharField(source='supplier_name', read_only=True)
    workStage = serializers.CharField(source='work_stage', read_only=True)
    documentsReceived = serializers.BooleanField(source='documents_received', read_only=True)
    cycleDate = serializers.DateField(source='cycle_date', read_only=True)
    cyclePlanned = serializers.DecimalField(source='cycle_planned', max_digits=12, decimal_places=2, read_only=True)
    class Meta:
        model = Payment
        fields = ('id','expenseId','expenseName','category','supplier','amount','date','workStage','allocation','documentsReceived','cycleDate','cyclePlanned')

class PaymentInputSerializer(serializers.Serializer):
    amount = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal('0.01'))
    date = serializers.DateField()
    documentsReceived = serializers.BooleanField(required=False, default=False)
