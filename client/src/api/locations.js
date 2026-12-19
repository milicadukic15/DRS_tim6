import api from './client'

// C - Jovana: ribolovne lokacije

// params: { q, water_type, season, time_of_day, difficulty, species_id, author_id,
//           night_fishing, is_free, kid_friendly, permit_required, sort, page, per_page }
export const getLocations = (params) =>
  api.get('/locations', { params }).then((res) => res.data)

export const getLocation = (id) => api.get(`/locations/${id}`).then((res) => res.data)

export const getFishSpecies = () => api.get('/locations/species').then((res) => res.data)

export const createLocation = (data) => api.post('/locations', data).then((res) => res.data)

export const updateLocation = (id, data) =>
  api.put(`/locations/${id}`, data).then((res) => res.data)

export const deleteLocation = (id) => api.delete(`/locations/${id}`).then((res) => res.data)

// Slika lokacije se salje posebno, kao fajl (A5 servis za slike)
export const uploadLocationImage = (id, file) => {
  const formData = new FormData()
  formData.append('image', file)
  return api.post(`/locations/${id}/image`, formData).then((res) => res.data)
}

// C4: ocene i omiljene
// stats: { avg_rating, ratings_count, favorites_count, my_rating, is_favorite }
export const getLocationStats = (id) =>
  api.get(`/locations/${id}/stats`).then((res) => res.data)

export const rateLocation = (id, value) =>
  api.put(`/locations/${id}/rating`, { value }).then((res) => res.data)

export const addFavorite = (id) => api.post(`/locations/${id}/favorite`).then((res) => res.data)

export const removeFavorite = (id) =>
  api.delete(`/locations/${id}/favorite`).then((res) => res.data)

export const getMyFavorites = () => api.get('/locations/favorites').then((res) => res.data)