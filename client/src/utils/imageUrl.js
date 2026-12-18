// U bazi je putanja slike bez servera (/uploads/...), pa se ispred dodaje adresa engine-a.
const SERVER_URL = (import.meta.env.VITE_API_URL || '').replace(/\/api\/?$/, '')

export function imageUrl(path) {
  if (!path) return null
  return path.startsWith('http') ? path : `${SERVER_URL}${path}`
}