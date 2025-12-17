from django.contrib import admin
from .models import FinancialOperation

@admin.register(FinancialOperation)
class FinancialOperationAdmin(admin.ModelAdmin):
    list_display = ['id', 'operation_type', 'amount', 'category', 'description', 'operation_date']
    list_filter = ['operation_type', 'category', 'operation_date']
    search_fields = ['description', 'category']
    date_hierarchy = 'operation_date'
    ordering = ['-operation_date', '-created_at']