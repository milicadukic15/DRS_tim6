import api from './client'

// Salje zahtev za ulogu autora (za prijavljenog ribolovca)
export const createRoleRequest = () =>
  api.post('/role-requests').then((res) => res.data)

// Moj poslednji zahtev ili null ako ga nikad nisam poslao
export const getMyRoleRequest = () =>
  api.get('/role-requests/me').then((res) => res.data.request)