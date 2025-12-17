from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import FinancialOperation

class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '用户名'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': '密码'})
    )

class FinancialOperationForm(forms.ModelForm):
    class Meta:
        model = FinancialOperation
        fields = ['amount', 'description', 'operation_type', 'category', 'operation_date']
        widgets = {
            'operation_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'description': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter description'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': '0.00'}),
            'operation_type': forms.Select(attrs={'class': 'form-control'}),
            'category': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter category'}),
        }
        labels = {
            'amount': 'amount',
            'description': 'description',
            'operation_type': 'Operation Type',
            'category': 'category',
            'operation_date': 'Operation Date',
        }