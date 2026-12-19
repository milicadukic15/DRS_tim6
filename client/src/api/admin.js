import api from './client'

export const getUsers = () => api.get('/admin/users').then((res) => res.data.users)

export const deleteUser = (id) => api.delete(`/admin/users/${id}`).then((res) => res.data)

export const getRoleRequests = () =>
  api.get('/admin/role-requests').then((res) => res.data.requests)

export const approveRoleRequest = (id) =>
  api.post(`/admin/role-requests/${id}/approve`).then((res) => res.data)

export const rejectRoleRequest = (id, reason) =>
  api.post(`/admin/role-requests/${id}/reject`, { reason }).then((res) => res.data)