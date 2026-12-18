import api from './client'

export const getComments = (locationId) =>
  api.get(`/locations/${locationId}/comments`).then((res) => res.data)

export const createComment = (locationId, { title, text, image }) => {
  const formData = new FormData()
  formData.append('title', title)
  formData.append('text', text)
  if (image) formData.append('image', image)
  return api.post(`/locations/${locationId}/comments`, formData).then((res) => res.data)
}

export const deleteComment = (commentId) => api.delete(`/comments/${commentId}`)