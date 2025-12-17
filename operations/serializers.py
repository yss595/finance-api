from rest_framework import serializers
from .models import FinancialOperation
from datetime import date

class FinancialOperationSerializer(serializers.ModelSerializer):
    # 添加详情链接字段
    url = serializers.HyperlinkedIdentityField(
        view_name='financialoperation-detail',
        lookup_field='pk'
    )
    operation_type_display = serializers.CharField(source='get_operation_type_display', read_only=True)

    class Meta:
        model = FinancialOperation
        fields = ['id', 'url', 'amount', 'description', 'operation_type', 'operation_type_display',
                  'category', 'operation_date', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate_operation_date(self, value):
        if value > date.today():
            raise serializers.ValidationError("The operation date cannot be a future date")
        return value

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("金额必须为正数")
        return value