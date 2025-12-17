from django.db import models
from django.core.exceptions import ValidationError
from datetime import date

class FinancialOperation(models.Model):
    OPERATION_TYPES = [
        ('income', 'income'),
        ('expense', 'expenditure'),
    ]

    amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="金额")
    description = models.CharField(max_length=255, verbose_name="描述")
    operation_type = models.CharField(max_length=10, choices=OPERATION_TYPES, verbose_name="操作类型")
    category = models.CharField(max_length=100, verbose_name="类别")
    operation_date = models.DateField(default=date.today, verbose_name="操作日期")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    def clean(self):
        """数据验证"""
        if self.operation_date > date.today():
            raise ValidationError({'operation_date': 'The operation date cannot be a future date'})
        if self.amount <= 0:
            raise ValidationError({'amount': '金额必须为正数'})

    def save(self, *args, **kwargs):
        self.full_clean()  # 调用验证
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.get_operation_type_display()}: {self.amount} - {self.description}"

    class Meta:
        verbose_name = "财务操作"
        verbose_name_plural = "财务操作"
        ordering = ['-operation_date', '-created_at']
        permissions = [
            ("can_view_operation", "可以查看财务操作"),
            ("can_add_operation", "可以添加财务操作"),
            ("can_change_operation", "可以修改财务操作"),
            ("can_delete_operation", "可以删除财务操作"),
        ]