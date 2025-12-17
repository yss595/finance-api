from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.views import LoginView
from django.contrib.auth import login, logout
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from django.db.models import Sum, Count, Avg

from .models import FinancialOperation
from .forms import FinancialOperationForm, LoginForm
from .serializers import FinancialOperationSerializer


# ==================== 认证视图 ====================
class CustomLoginView(LoginView):
    template_name = 'operations/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        login(self.request, form.get_user())
        messages.success(self.request, f'欢迎回来，{form.get_user().username}！')
        return redirect(self.get_success_url())


# 自定义登出视图 - 允许GET和POST请求
@require_http_methods(["GET", "POST"])
@login_required
def custom_logout(request):
    logout(request)
    messages.success(request, '您已成功退出系统。')
    return redirect('home')


# ==================== Web 界面视图（带权限控制） ====================
class FinancialOperationListView(LoginRequiredMixin, ListView):
    model = FinancialOperation
    template_name = 'operations/operation_list.html'
    context_object_name = 'operations'
    paginate_by = 10
    login_url = '/login/'

    def get_queryset(self):
        queryset = super().get_queryset()
        search_query = self.request.GET.get('search', '')
        if search_query:
            queryset = queryset.filter(
                Q(description__icontains=search_query) |
                Q(category__icontains=search_query)
            )
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('search', '')
        context['can_add'] = self.request.user.has_perm('operations.can_add_operation')
        context['can_change'] = self.request.user.has_perm('operations.can_change_operation')
        context['can_delete'] = self.request.user.has_perm('operations.can_delete_operation')
        return context


class FinancialOperationDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    model = FinancialOperation
    template_name = 'operations/operation_detail.html'
    context_object_name = 'operation'
    permission_required = 'operations.can_view_operation'
    login_url = '/login/'


class FinancialOperationCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = FinancialOperation
    form_class = FinancialOperationForm
    template_name = 'operations/operation_form.html'
    success_url = reverse_lazy('operation_list')
    permission_required = 'operations.can_add_operation'
    login_url = '/login/'

    def form_valid(self, form):
        messages.success(self.request, 'Operation record created successfully！')
        return super().form_valid(form)


class FinancialOperationUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = FinancialOperation
    form_class = FinancialOperationForm
    template_name = 'operations/operation_form.html'
    success_url = reverse_lazy('operation_list')
    permission_required = 'operations.can_change_operation'
    login_url = '/login/'

    def form_valid(self, form):
        messages.success(self.request, 'Operation record updated successfully！')
        return super().form_valid(form)


class FinancialOperationDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    model = FinancialOperation
    template_name = 'operations/operation_confirm_delete.html'
    success_url = reverse_lazy('operation_list')
    permission_required = 'operations.can_delete_operation'
    login_url = '/login/'

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Operation record deleted successfully！')
        return super().delete(request, *args, **kwargs)


@login_required(login_url='/login/')
def home(request):
    return render(request, 'operations/home.html')


# ==================== API 视图 ====================
class FinancialOperationViewSet(viewsets.ModelViewSet):
    """
    API端点，允许查看和编辑财务操作
    支持标准的CRUD操作和自定义搜索
    """
    queryset = FinancialOperation.objects.all()
    serializer_class = FinancialOperationSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = ['operation_type', 'category', 'operation_date']
    search_fields = ['description', 'category', 'operation_type']
    ordering_fields = ['amount', 'operation_date', 'created_at']
    ordering = ['-operation_date']  # 默认排序

    def get_queryset(self):
        """
        重写get_queryset以支持更复杂的过滤
        """
        queryset = FinancialOperation.objects.all()

        # 按金额范围过滤
        min_amount = self.request.query_params.get('min_amount')
        max_amount = self.request.query_params.get('max_amount')

        if min_amount:
            queryset = queryset.filter(amount__gte=min_amount)
        if max_amount:
            queryset = queryset.filter(amount__lte=max_amount)

        # 按日期范围过滤
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')

        if start_date:
            queryset = queryset.filter(operation_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(operation_date__lte=end_date)

        return queryset

    @action(detail=False, methods=['get'])
    def search(self, request):
        """
        自定义搜索端点 - 支持多字段搜索和过滤
        """
        queryset = self.get_queryset()

        # 获取查询参数
        operation_type = request.query_params.get('type')
        category = request.query_params.get('category')
        min_amount = request.query_params.get('min_amount')
        max_amount = request.query_params.get('max_amount')
        description = request.query_params.get('description')

        # 应用过滤器
        if operation_type:
            queryset = queryset.filter(operation_type=operation_type)
        if category:
            queryset = queryset.filter(category__icontains=category)
        if min_amount:
            queryset = queryset.filter(amount__gte=float(min_amount))
        if max_amount:
            queryset = queryset.filter(amount__lte=float(max_amount))
        if description:
            queryset = queryset.filter(description__icontains=description)

        # 分页
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """
        获取统计信息
        """
        queryset = self.get_queryset()

        stats = {
            'total_operations': queryset.count(),
            'total_income': queryset.filter(operation_type='income').aggregate(Sum('amount'))['amount__sum'] or 0,
            'total_expense': queryset.filter(operation_type='expense').aggregate(Sum('amount'))['amount__sum'] or 0,
            'average_amount': queryset.aggregate(Avg('amount'))['amount__avg'] or 0,
            'income_count': queryset.filter(operation_type='income').count(),
            'expense_count': queryset.filter(operation_type='expense').count(),
        }

        return Response(stats)