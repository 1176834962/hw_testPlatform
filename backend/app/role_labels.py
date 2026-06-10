"""角色文案：仅管理员与组员，无组长等概念。"""

from app.models import Permission, User, UserRole

ADMIN_DISPLAY_NAME = "管理员"
MEMBER_ROLE_LABEL = "组员"


def is_admin(user: User) -> bool:
    return user.role == UserRole.admin


def member_permission_label(permission: Permission) -> str:
    return "可编辑" if permission == Permission.edit else "只读"
