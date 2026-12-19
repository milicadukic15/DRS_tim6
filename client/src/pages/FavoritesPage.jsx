import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getMyFavorites } from '../api/locations'
import LocationCard from '../components/LocationCard'
import '../styles/locations.css'

// C4 - Jovana: lista "Moje omiljene"
export default function FavoritesPage() {
  const [items, setItems] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    getMyFavorites()
      .then(setItems)
      .catch((err) => setError(err.response?.data?.error || 'Server nije dostupan.'))
  }, [])

  if (error) return <p className="error">{error}</p>
  if (!items) return <p>Učitavam...</p>

  return (
    <div>
      <h1>Moje omiljene lokacije</h1>
      {items.length === 0 ? (
        <p>
          Još nemaš omiljenih lokacija. Pogledaj <Link to="/locations">sve lokacije</Link> i dodaj
          one koje ti se sviđaju.
        </p>
      ) : (
        <div className="location-grid">
          {items.map((loc) => (
            <LocationCard key={loc.id} location={loc} />
          ))}
        </div>
      )}
    </div>
  )
}