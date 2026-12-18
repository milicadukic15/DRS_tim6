import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { createLocation, getFishSpecies, getLocation, updateLocation } from '../api/locations'
import { useAuth } from '../context/AuthContext'
import { DIFFICULTIES, FLAGS, SEASONS, TIMES_OF_DAY, WATER_TYPES } from '../locationOptions'
import '../styles/locations.css'

const EMPTY = {
  name: '', latitude: '', longitude: '', water_type: '', season: '', time_of_day: '',
  trip_duration: '', difficulty: '', recommended_anglers: '', equipment: '', technique: '',
  image_url: '', night_fishing: false, is_free: false, kid_friendly: false,
  permit_required: false, species_ids: [],
}

const URL_RE = /^https?:\/\/\S+$/

// Ista pravila kao na serveru (spec trazi validaciju na obe strane)
function validate(f) {
  const e = {}
  if (!f.name.trim()) e.name = 'Naziv je obavezno polje.'
  else if (f.name.trim().length > 120) e.name = 'Naziv može imati najviše 120 karaktera.'

  const lat = Number(f.latitude)
  if (f.latitude === '' || Number.isNaN(lat)) e.latitude = 'Geografska širina je obavezna i mora biti broj.'
  else if (lat < -90 || lat > 90) e.latitude = 'Geografska širina mora biti između -90 i 90.'

  const lng = Number(f.longitude)
  if (f.longitude === '' || Number.isNaN(lng)) e.longitude = 'Geografska dužina je obavezna i mora biti broj.'
  else if (lng < -180 || lng > 180) e.longitude = 'Geografska dužina mora biti između -180 i 180.'

  if (!f.water_type) e.water_type = 'Izaberi tip vode.'
  if (!f.season) e.season = 'Izaberi sezonu.'
  if (!f.time_of_day) e.time_of_day = 'Izaberi doba dana.'
  if (!f.difficulty) e.difficulty = 'Izaberi težinu.'

  if (!f.trip_duration.trim()) e.trip_duration = 'Trajanje izleta je obavezno polje.'
  else if (f.trip_duration.trim().length > 30) e.trip_duration = 'Trajanje može imati najviše 30 karaktera.'

  const anglers = Number(f.recommended_anglers)
  if (!Number.isInteger(anglers) || anglers < 1 || anglers > 100) {
    e.recommended_anglers = 'Preporučeni broj ribolovaca mora biti ceo broj od 1 do 100.'
  }

  if (!f.equipment.trim()) e.equipment = 'Oprema i mamci su obavezno polje.'
  if (!f.technique.trim()) e.technique = 'Tehnika ribolova je obavezno polje.'
  if (f.image_url.trim() && !URL_RE.test(f.image_url.trim())) {
    e.image_url = 'Slika mora biti ispravan link (http:// ili https://).'
  }
  if (f.species_ids.length === 0) e.species_ids = 'Izaberi bar jednu ciljnu ribu.'
  return e
}

// Podaci za server: brojevi kao brojevi, tekst bez razmaka na krajevima
function toPayload(f) {
  return {
    ...f,
    name: f.name.trim(),
    latitude: Number(f.latitude),
    longitude: Number(f.longitude),
    trip_duration: f.trip_duration.trim(),
    recommended_anglers: Number(f.recommended_anglers),
    equipment: f.equipment.trim(),
    technique: f.technique.trim(),
    image_url: f.image_url.trim(),
  }
}

// Lokacija sa servera -> vrednosti forme
function fromLocation(loc) {
  const form = {}
  for (const key of Object.keys(EMPTY)) form[key] = loc[key] ?? EMPTY[key]
  form.latitude = String(loc.latitude)
  form.longitude = String(loc.longitude)
  form.recommended_anglers = String(loc.recommended_anglers)
  form.image_url = loc.image_url || ''
  form.species_ids = loc.species.map((s) => s.id)
  return form
}

function FieldError({ errors, name }) {
  return errors[name] ? <span className="field-error">{errors[name]}</span> : null
}

// Ista stranica za novu lokaciju (/locations/new) i izmenu (/locations/:id/edit)
export default function LocationFormPage() {
  const { id } = useParams()
  const isEdit = Boolean(id)
  const { user } = useAuth()
  const navigate = useNavigate()

  const [form, setForm] = useState(EMPTY)
  const [species, setSpecies] = useState([])
  const [errors, setErrors] = useState({})
  const [formError, setFormError] = useState('')
  const [loading, setLoading] = useState(isEdit)
  const [loadError, setLoadError] = useState('')
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    getFishSpecies().then(setSpecies).catch(() => setFormError('Ne mogu da učitam vrste ribe.'))
  }, [])

  useEffect(() => {
    if (!isEdit) return
    getLocation(id)
      .then((loc) => {
        if (loc.author_id !== user.id) {
          setLoadError('Samo autor lokacije može da je menja.')
          return
        }
        setForm(fromLocation(loc))
      })
      .catch((err) => setLoadError(err.response?.data?.error || 'Lokacija nije pronađena.'))
      .finally(() => setLoading(false))
  }, [id, isEdit, user.id])

  const onChange = (e) => {
    const { name, value, type, checked } = e.target
    setForm({ ...form, [name]: type === 'checkbox' ? checked : value })
  }

  const toggleSpecies = (speciesId) => {
    const selected = form.species_ids.includes(speciesId)
      ? form.species_ids.filter((sid) => sid !== speciesId)
      : [...form.species_ids, speciesId]
    setForm({ ...form, species_ids: selected })
  }

  const onSubmit = async (e) => {
    e.preventDefault()
    setFormError('')
    const clientErrors = validate(form)
    setErrors(clientErrors)
    if (Object.keys(clientErrors).length > 0) {
      setFormError('Proveri označena polja.')
      return
    }

    setSaving(true)
    try {
      const saved = isEdit
        ? await updateLocation(id, toPayload(form))
        : await createLocation(toPayload(form))
      navigate(`/locations/${saved.id}`)
    } catch (err) {
      const data = err.response?.data
      if (data) {
        setErrors(data.fields || {})
        setFormError(data.error || 'Čuvanje nije uspelo.')
      } else {
        setFormError('Server nije dostupan.')
      }
    } finally {
      setSaving(false)
    }
  }

  if (loading) return <p>Učitavam...</p>
  if (loadError) return <p className="error">{loadError}</p>

  const select = (name, label, options) => (
    <div className="field">
      <label htmlFor={name}>{label}</label>
      <select id={name} name={name} value={form[name]} onChange={onChange}>
        <option value="">Izaberi...</option>
        {Object.entries(options).map(([value, text]) => (
          <option key={value} value={value}>{text}</option>
        ))}
      </select>
      <FieldError errors={errors} name={name} />
    </div>
  )

  return (
    <form className="form form-wide" onSubmit={onSubmit} noValidate>
      <h1>{isEdit ? 'Izmena lokacije' : 'Nova lokacija'}</h1>
      {formError && <p className="error">{formError}</p>}

      <div className="field">
        <label htmlFor="name">Naziv lokacije</label>
        <input id="name" name="name" value={form.name} onChange={onChange} placeholder="npr. Dunav kod Banatske Palanke" />
        <FieldError errors={errors} name="name" />
      </div>

      <div className="form-row">
        <div className="field">
          <label htmlFor="latitude">Geografska širina (−90 do 90)</label>
          <input id="latitude" name="latitude" type="number" step="any" value={form.latitude} onChange={onChange} placeholder="44.82" />
          <FieldError errors={errors} name="latitude" />
        </div>
        <div className="field">
          <label htmlFor="longitude">Geografska dužina (−180 do 180)</label>
          <input id="longitude" name="longitude" type="number" step="any" value={form.longitude} onChange={onChange} placeholder="21.33" />
          <FieldError errors={errors} name="longitude" />
        </div>
      </div>

      <div className="form-row">
        {select('water_type', 'Tip vode', WATER_TYPES)}
        {select('difficulty', 'Težina ribolova', DIFFICULTIES)}
      </div>
      <div className="form-row">
        {select('season', 'Preporučena sezona', SEASONS)}
        {select('time_of_day', 'Preporučeno doba dana', TIMES_OF_DAY)}
      </div>

      <div className="form-row">
        <div className="field">
          <label htmlFor="trip_duration">Trajanje izleta</label>
          <input id="trip_duration" name="trip_duration" value={form.trip_duration} onChange={onChange} placeholder="npr. 4–6 h" />
          <FieldError errors={errors} name="trip_duration" />
        </div>
        <div className="field">
          <label htmlFor="recommended_anglers">Preporučeni broj ribolovaca</label>
          <input id="recommended_anglers" name="recommended_anglers" type="number" min="1" max="100" value={form.recommended_anglers} onChange={onChange} />
          <FieldError errors={errors} name="recommended_anglers" />
        </div>
      </div>

      <div className="field">
        <label>Ciljna riba (jedna ili više)</label>
        <div className="checkbox-group">
          {species.map((s) => (
            <label key={s.id}>
              <input type="checkbox" checked={form.species_ids.includes(s.id)} onChange={() => toggleSpecies(s.id)} />
              {s.name}
            </label>
          ))}
        </div>
        <FieldError errors={errors} name="species_ids" />
      </div>

      <div className="field">
        <label htmlFor="equipment">Oprema i mamci</label>
        <textarea id="equipment" name="equipment" value={form.equipment} onChange={onChange} />
        <FieldError errors={errors} name="equipment" />
      </div>

      <div className="field">
        <label htmlFor="technique">Koraci i tehnika ribolova</label>
        <textarea id="technique" name="technique" value={form.technique} onChange={onChange} />
        <FieldError errors={errors} name="technique" />
      </div>

      {/* Dok A5 (upload slika) nije gotov, slika se unosi kao link */}
      <div className="field">
        <label htmlFor="image_url">Slika lokacije (link)</label>
        <input id="image_url" name="image_url" value={form.image_url} onChange={onChange} placeholder="https://..." />
        <FieldError errors={errors} name="image_url" />
      </div>

      <div className="field">
        <label>Dodatne oznake</label>
        <div className="checkbox-group">
          {Object.entries(FLAGS).map(([name, label]) => (
            <label key={name}>
              <input type="checkbox" name={name} checked={form[name]} onChange={onChange} />
              {label}
            </label>
          ))}
        </div>
      </div>

      <div className="form-actions">
        <button className="btn" type="submit" disabled={saving}>
          {saving ? 'Čuvam...' : isEdit ? 'Sačuvaj izmene' : 'Objavi lokaciju'}
        </button>
        <button className="btn btn-secondary" type="button" onClick={() => navigate(-1)}>
          Otkaži
        </button>
      </div>
    </form>
  )
}