import api from './client'

export const register = (data) =>
  api.post('/auth/register', data).then((res) => res.data)