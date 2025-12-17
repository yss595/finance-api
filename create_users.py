# 在项目根目录创建此文件
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'finance_api.settings')
django.setup()

from django.contrib.auth.models import User, Permission, Group
from django.contrib.contenttypes.models import ContentType
from operations.models import FinancialOperation


def create_users_and_groups():
    # 创建用户组
    viewer_group, created = Group.objects.get_or_create(name='查看者')
    editor_group, created = Group.objects.get_or_create(name='编辑者')
    admin_group, created = Group.objects.get_or_create(name='管理员')

    # 获取权限
    content_type = ContentType.objects.get_for_model(FinancialOperation)

    view_perm = Permission.objects.get(codename='can_view_operation')
    add_perm = Permission.objects.get(codename='can_add_operation')
    change_perm = Permission.objects.get(codename='can_change_operation')
    delete_perm = Permission.objects.get(codename='can_delete_operation')

    # 分配权限到组
    viewer_group.permissions.set([view_perm])
    editor_group.permissions.set([view_perm, add_perm, change_perm])
    admin_group.permissions.set([view_perm, add_perm, change_perm, delete_perm])

    # 创建测试用户
    users_data = [
        {'username': 'viewer', 'password': 'viewer123', 'group': viewer_group},
        {'username': 'editor', 'password': 'editor123', 'group': editor_group},
        {'username': 'admin', 'password': 'admin123', 'group': admin_group},
    ]

    for user_data in users_data:
        user, created = User.objects.get_or_create(
            username=user_data['username'],
            defaults={'is_staff': False}
        )
        user.set_password(user_data['password'])
        user.save()
        user.groups.add(user_data['group'])
        print(f"创建用户: {user_data['username']}")

    # 创建超级用户
    if not User.objects.filter(username='superuser').exists():
        superuser = User.objects.create_superuser(
            username='superuser',
            email='superuser@example.com',
            password='superuser123'
        )
        print("创建超级用户: superuser")


if __name__ == '__main__':
    create_users_and_groups()
    print("用户和组创建完成！")
    print("\n测试账户:")
    print("查看者: viewer / viewer123")
    print("编辑者: editor / editor123")
    print("管理员: admin / admin123")
    print("超级用户: superuser / superuser123")