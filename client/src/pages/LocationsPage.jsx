import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { getFishSpecies, getLocations } from '../api/locations'
import LocationCard from '../components/LocationCard'
import { useAuth } from '../context/AuthContext'
import { DIFFICULTIES, FLAGS, SEASONS, TIMES_OF_DAY, WATER_TYPES } from '../locationOptions'
import '../styles/locations.css'

// Filteri koji su padajuce liste: parametar -> (naziv, opcije)
const SELECT_FILTERS = {
  water_type: ['Tip vode', WATER_TYPES],
  season: ['Sezona', SEASONS],
  time_of_day: ['Doba dana', TIMES_OF_DAY],
  difficulty: ['Težina', DIFFICULTIES],
}

const SORTS = { newest: 'Najnovije', oldest: 'Najstarije', name: 'Po nazivu' }

// Filteri se cuvaju u adresi (?q=dunav&water_type=river), pa rade i Nazad i F5
export default function LocationsPage() {
  const { user } = useAuth()
  const [searchParams, setSearchParams] = useSearchParams()
  const [form, setForm] = useState(() => Object.fromEntries(searchParams))
  const [species, setSpecies] = useState([])
  const [data, setData] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    getFishSpecies().then(setSpecies).catch(() => setSpecies([]))
  }, [])

  useEffect(() => {
    getLocations(Object.fromEntries(searchParams))
      .then((result) => {
        setData(result)
        setError('')
      })
      .catch((err) => setError(err.response?.data?.error || 'Server nije dostupan.'))
  }, [searchParams])

  const onChange = (e) => {
    const { name, value, type, checked } = e.target
    const next = { ...form }
    if (type === 'checkbox') {
      if (checked) next[name] = 'true'
      else delete next[name]
    } else if (value) {
      next[name] = value
    } else {
      delete next[name]
    }
    setForm(next)
  }

  const onSearch = (e) => {
    e.preventDefault()
    const params = { ...form }
    delete params.page // nova pretraga krece od prve strane
    setSearchParams(params)
  }

  const onReset = () => {
    setForm({})
    setSearchParams({})
  }

  const goToPage = (page) => setSearchParams({ ...Object.fromEntries(searchParams), page })

  return (
    <div>
      <div className="page-header">
        <h1>Ribolovne lokacije</h1>
        {user?.role === 'author' && (
          <Link to="/locations/new" className="btn btn-link">+ Nova lokacija</Link>
        )}
      </div>

      <form className="filters" onSubmit={onSearch}>
        <div className="field filters-search">
          <label htmlFor="q">Pretraga po nazivu</label>
          <input id="q" name="q" value={form.q || ''} onChange={onChange} placeholder="npr. Dunav" />
        </div>

        {Object.entries(SELECT_FILTERS).map(([name, [label, options]]) => (
          <div className="field" key={name}>
            <label htmlFor={name}>{label}</label>
            <select id={name} name={name} value={form[name] || ''} onChange={onChange}>
              <option value="">Sve</option>
              {Object.entries(options).map(([value, text]) => (
                <option key={value} value={value}>{text}</option>
              ))}
            </select>
          </div>
        ))}

        <div className="field">
          <label htmlFor="species_id">Ciljna riba</label>
          <select id="species_id" name="species_id" value={form.species_id || ''} onChange={onChange}>
            <option value="">Sve</option>
            {species.map((s) => (
              <option key={s.id} value={s.id}>{s.name}</option>
            ))}
          </select>
        </div>

        <div className="field">
          <label htmlFor="sort">Sortiranje</label>
          <select id="sort" name="sort" value={form.sort || 'newest'} onChange={onChange}>
            {Object.entries(SORTS).map(([value, text]) => (
              <option key={value} value={value}>{text}</option>
            ))}
          </select>
        </div>

        <div className="filters-flags">
          {Object.entries(FLAGS).map(([name, label]) => (
            <label key={name}>
              <input type="checkbox" name={name} checked={form[name] === 'true'} onChange={onChange} />
              {label}
            </label>
          ))}
        </div>

        <div className="filters-actions">
          <button className="btn" type="submit">Pretraži</button>
          <button className="btn btn-secondary" type="button" onClick={onReset}>Poništi filtere</button>
        </div>
      </form>

      {error && <p className="error">{error}</p>}
      {!data && !error && <p>Učitavam...</p>}

      {data && (
        <>
          <p className="muted">Pronađeno lokacija: {data.total}</p>
          {data.items.length === 0 ? (
            <p>Nema lokacija za izabrane filtere.</p>
          ) : (
            <div className="location-grid">
              {data.items.map((loc) => (
                <LocationCard key={loc.id} location={loc} />
              ))}
            </div>
          )}

          {data.pages > 1 && (
            <div className="pagination">
              <button className="btn btn-secondary" disabled={data.page <= 1} onClick={() => goToPage(data.page - 1)}>
                ← Prethodna
              </button>
              <span>Strana {data.page} od {data.pages}</span>
              <button className="btn btn-secondary" disabled={data.page >= data.pages} onClick={() => goToPage(data.page + 1)}>
                Sledeća →
              </button>
            </div>
          )}
        </>
      )}
    </div>
  )
}