/** 平台角色：仅管理员、组员（组员再分查看/编辑数据权限） */

export const USER_ROLE_ADMIN = 'admin'
export const USER_ROLE_MEMBER = 'employee'

export function isAdminRole(user) {
  return user?.role === USER_ROLE_ADMIN
}

/** 侧栏/个人身份 */
export function getIdentityLabel(user) {
  return isAdminRole(user) ? '管理员' : '组员'
}

/** 组员的数据权限说明（管理员无此项） */
export function getMemberPermissionLabel(permission) {
  return permission === 'edit' ? '可编辑' : '只读'
}

/** 侧栏完整角色文案 */
export function getRoleBadgeText(user, canEdit) {
  if (isAdminRole(user)) return '管理员'
  const perm = getMemberPermissionLabel(user?.permission)
  return `组员 · ${perm}`
}
