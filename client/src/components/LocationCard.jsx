import { Link } from 'react-router-dom'
import { DIFFICULTIES, WATER_TYPES } from '../locationOptions'

// C - Jovana: kartica lokacije u listi
export default function LocationCard({ location }) {
  return (
    <Link to={`/locations/${location.id}`} className="location-card">
      {location.image_url ? (
        <img src={location.image_url} alt={location.name} />
      ) : (
        <div className="no-image">Nema slike</div>
      )}
      <div className="location-card-body">
        <h3>{location.name}</h3>
        <span className="muted">
          {WATER_TYPES[location.water_type]} · {DIFFICULTIES[location.difficulty]}
        </span>
        <div className="tags">
          {location.species.map((s) => (
            <span key={s.id} className="tag">{s.name}</span>
          ))}
        </div>
        <span className="muted">
          Autor:{' '}
          {location.author
            ? `${location.author.first_name} ${location.author.last_name}`
            : 'obrisan korisnik'}
        </span>
      </div>
    </Link>
  )
}