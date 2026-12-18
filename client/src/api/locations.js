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