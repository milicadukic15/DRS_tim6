import api from './client'

export const updateProfile = (data) => api.put('/profile', data).then((res) => res.data)

export const changePassword = (current_password, new_password) =>
  api.put('/profile/password', { current_password, new_password }).then((res) => res.data)

export const uploadProfileImage = (file) => {
  const formData = new FormData()
  formData.append('image', file)
  return api.post('/profile/image', formData).then((res) => res.data)
}