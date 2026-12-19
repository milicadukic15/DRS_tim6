import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { deleteLocation, getLocation } from '../api/locations'
import RatingFavorite from '../components/RatingFavorite'
import { useAuth } from '../context/AuthContext'
import { DIFFICULTIES, FLAGS, SEASONS, TIMES_OF_DAY, WATER_TYPES } from '../locationOptions'
import '../styles/locations.css'

function Detail({ label, children }) {
  return (
    <div className="detail-item">
      <span className="muted">{label}</span>
      {children}
    </div>
  )
}

export default function LocationDetailPage() {
  const { id } = useParams()
  const { user } = useAuth()
  const navigate = useNavigate()
  const [location, setLocation] = useState(null)
  const [error, setError] = useState('')
  const [deleting, setDeleting] = useState(false)

  useEffect(() => {
    getLocation(id)
      .then((loc) => {
        setLocation(loc)
        setError('')
      })
      .catch((err) => setError(err.response?.data?.error || 'Server nije dostupan.'))
  }, [id])

  const onDelete = async () => {
    if (!window.confirm(`Da li sigurno želiš da obrišeš lokaciju „${location.name}”?`)) return
    setDeleting(true)
    try {
      await deleteLocation(location.id)
      navigate('/locations')
    } catch (err) {
      setError(err.response?.data?.error || 'Brisanje nije uspelo.')
      setDeleting(false)
    }
  }

  // location?.id se proverava jer pri prelasku na drugu lokaciju stara jos stoji dok nova ne stigne
  const loaded = location && String(location.id) === id
  if (error && !loaded) return <p className="error">{error}</p>
  if (!loaded) return <p>Učitavam...</p>

  const isOwner = user && location.author_id === user.id
  const flags = Object.entries(FLAGS).filter(([name]) => location[name])

  return (
    <div>
      <div className="page-header">
        <h1>{location.name}</h1>
        {isOwner && (
          <div className="form-actions">
            <Link to={`/locations/${location.id}/edit`} className="btn btn-link">Izmeni</Link>
            <button className="btn btn-danger" onClick={onDelete} disabled={deleting}>
              {deleting ? 'Brišem...' : 'Obriši'}
            </button>
          </div>
        )}
      </div>
      {error && <p className="error">{error}</p>}

      <p className="muted">
        Autor:{' '}
        {location.author
          ? `${location.author.first_name} ${location.author.last_name}`
          : 'obrisan korisnik'}
        {' · '}objavljeno {new Date(location.created_at).toLocaleDateString('sr-RS')}
      </p>

      {location.image_url && <img className="location-hero" src={location.image_url} alt={location.name} />}

      <div className="detail-grid">
        <Detail label="Tip vode">{WATER_TYPES[location.water_type]}</Detail>
        <Detail label="Težina">{DIFFICULTIES[location.difficulty]}</Detail>
        <Detail label="Sezona">{SEASONS[location.season]}</Detail>
        <Detail label="Doba dana">{TIMES_OF_DAY[location.time_of_day]}</Detail>
        <Detail label="Trajanje izleta">{location.trip_duration}</Detail>
        <Detail label="Preporučeni broj ribolovaca">{location.recommended_anglers}</Detail>
        <Detail label="Koordinate">
          {location.latitude}, {location.longitude}
        </Detail>
      </div>

      <div className="tags">
        {location.species.map((s) => (
          <span key={s.id} className="tag">{s.name}</span>
        ))}
        {flags.map(([name, label]) => (
          <span key={name} className="tag">✓ {label}</span>
        ))}
      </div>

      <section className="section">
        <h2>Oprema i mamci</h2>
        <p className="detail-text">{location.equipment}</p>
      </section>

      <section className="section">
        <h2>Koraci i tehnika ribolova</h2>
        <p className="detail-text">{location.technique}</p>
      </section>

      <RatingFavorite location={location} />

      {/* D6 (Anđela): <ForecastSection location={location} /> */}
      <section className="section" id="forecast">
        <h2>Prognoza za ribolov</h2>
        <p className="muted">Uskoro.</p>
      </section>

      {/* D4 (Anđela): <CatchSection locationId={location.id} /> */}
      <section className="section" id="catches">
        <h2>Dnevnik ulova</h2>
        <p className="muted">Uskoro.</p>
      </section>

      {/* A7 (Milica): <CommentSection locationId={location.id} /> */}
      <section className="section" id="comments">
        <h2>Komentari</h2>
        <p className="muted">Uskoro.</p>
      </section>
    </div>
  )
}