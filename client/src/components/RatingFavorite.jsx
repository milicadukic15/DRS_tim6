import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { addFavorite, getLocationStats, rateLocation, removeFavorite } from '../api/locations'
import { useAuth } from '../context/AuthContext'

// 1 ocena, 2-4 ocene, 5+ ocena (11-14 ocena)
function ratingsLabel(n) {
  const last = n % 10
  const lastTwo = n % 100
  if (last === 1 && lastTwo !== 11) return `${n} ocena`
  if (last >= 2 && last <= 4 && (lastTwo < 12 || lastTwo > 14)) return `${n} ocene`
  return `${n} ocena`
}

// C4 - Jovana: ocena (1-5) i omiljene na stranici lokacije
export default function RatingFavorite({ location }) {
  const { user } = useAuth()
  const [stats, setStats] = useState(null)
  const [hover, setHover] = useState(0)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    getLocationStats(location.id)
      .then(setStats)
      .catch(() => setError('Ne mogu da učitam ocene.'))
  }, [location.id, user?.id])

  const isOwner = user && location.author_id === user.id
  const canRate = user && !isOwner

  const run = async (action) => {
    setBusy(true)
    setError('')
    try {
      setStats(await action())
    } catch (err) {
      setError(err.response?.data?.fields?.value || err.response?.data?.error || 'Akcija nije uspela.')
    } finally {
      setBusy(false)
    }
  }

  const onRate = (value) => run(() => rateLocation(location.id, value))
  const onToggleFavorite = () =>
    run(() => (stats.is_favorite ? removeFavorite(location.id) : addFavorite(location.id)))

  if (!stats) return error ? <p className="error">{error}</p> : null

  const shown = hover || stats.my_rating || 0

  return (
    <section className="section rating-section">
      <div className="rating-summary">
        <span className="rating-big">
          {stats.avg_rating ? stats.avg_rating.toFixed(1) : '–'}
        </span>
        <div>
          <div className="stars stars-static">
            {[1, 2, 3, 4, 5].map((n) => (
              <span key={n} className={n <= Math.round(stats.avg_rating || 0) ? 'star on' : 'star'}>★</span>
            ))}
          </div>
          <span className="muted">
            {ratingsLabel(stats.ratings_count)} · u omiljenim kod {stats.favorites_count}
          </span>
        </div>
      </div>

      {canRate && (
        <div className="rating-mine">
          <span>{stats.my_rating ? 'Tvoja ocena:' : 'Oceni lokaciju:'}</span>
          <div className="stars" onMouseLeave={() => setHover(0)}>
            {[1, 2, 3, 4, 5].map((n) => (
              <button
                key={n}
                type="button"
                className={n <= shown ? 'star on' : 'star'}
                onMouseEnter={() => setHover(n)}
                onClick={() => onRate(n)}
                disabled={busy}
                aria-label={`Oceni ${n}`}
              >
                ★
              </button>
            ))}
          </div>
        </div>
      )}
      {isOwner && <p className="muted">Ne možeš da oceniš svoju lokaciju.</p>}

      {user ? (
        <button
          type="button"
          className={stats.is_favorite ? 'btn btn-secondary' : 'btn'}
          onClick={onToggleFavorite}
          disabled={busy}
        >
          {stats.is_favorite ? '♥ Ukloni iz omiljenih' : '♡ Dodaj u omiljene'}
        </button>
      ) : (
        <p className="muted">
          <Link to="/login">Prijavi se</Link> da oceniš lokaciju ili je dodaš u omiljene.
        </p>
      )}
      {error && <p className="error">{error}</p>}
    </section>
  )
}