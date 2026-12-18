// Ista pravila kao na serveru (app/utils/user_validation.py). Koriste registracija i profil.
export const EMAIL_RE = /^[^@\s]+@[^@\s]+\.[^@\s]+$/
export const TODAY = new Date().toISOString().slice(0, 10)

export function validateProfile(f) {
  const e = {}
  if (!f.first_name.trim()) e.first_name = 'Ime je obavezno polje.'
  if (!f.last_name.trim()) e.last_name = 'Prezime je obavezno polje.'
  if (!EMAIL_RE.test(f.email.trim())) e.email = 'Email nije ispravan.'
  if (!f.date_of_birth || f.date_of_birth >= TODAY) e.date_of_birth = 'Datum rođenja nije ispravan.'
  if (!['male', 'female'].includes(f.gender)) e.gender = 'Izaberi pol.'
  if (!f.country.trim()) e.country = 'Država je obavezno polje.'
  if (!f.street.trim()) e.street = 'Ulica je obavezno polje.'
  if (!f.street_number.trim()) e.street_number = 'Broj je obavezno polje.'
  return e
}

// Vraca poruku o gresci ili null
export function validatePassword(password) {
  if (password.length < 8) return 'Lozinka mora imati najmanje 8 karaktera.'
  if (new TextEncoder().encode(password).length > 72) return 'Lozinka je predugačka.'
  return null
}