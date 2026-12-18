import { useState } from 'react'
import { changePassword, updateProfile, uploadProfileImage } from '../api/profile'
import FormField from '../components/FormField'
import { ROLE_LABELS } from '../constants'
import RoleRequestPanel from '../components/RoleRequestPanel'
import { useAuth } from '../context/AuthContext'
import { imageUrl } from '../utils/imageUrl'
import { TODAY, validatePassword, validateProfile } from '../utils/userValidation'

const PROFILE_FIELDS = [
  'first_name', 'last_name', 'email', 'date_of_birth',
  'gender', 'country', 'street', 'street_number',
]
const IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp']
const MAX_IMAGE_MB = 5

function readError(err) {
  const data = err.response?.data
  return { fields: data?.fields || {}, message: data?.error || 'Server nije dostupan.' }
}

function ProfileImage({ user, onUpdated }) {
  const [error, setError] = useState('')
  const [uploading, setUploading] = useState(false)

  const onChange = async (e) => {
    const file = e.target.files[0]
    e.target.value = '' // da isti fajl moze ponovo da se izabere
    if (!file) return
    setError('')
    if (!IMAGE_TYPES.includes(file.type)) {
      setError('Dozvoljeni formati: JPG, PNG, WEBP.')
      return
    }
    if (file.size > MAX_IMAGE_MB * 1024 * 1024) {
      setError(`Najveća dozvoljena veličina je ${MAX_IMAGE_MB} MB.`)
      return
    }
    setUploading(true)
    try {
      await uploadProfileImage(file)
      await onUpdated()
    } catch (err) {
      const { fields, message } = readError(err)
      setError(fields.image || message)
    } finally {
      setUploading(false)
    }
  }

  const src = imageUrl(user.profile_image_url)
  const initials = `${user.first_name[0] || ''}${user.last_name[0] || ''}`

  return (
    <div className="profile-header">
      {src ? <img className="avatar" src={src} alt="Slika profila" /> : <div className="avatar">{initials}</div>}
      <div>
        <h1>
          {user.first_name} {user.last_name}
        </h1>
        <p>
          {ROLE_LABELS[user.role]} · član od {new Date(user.created_at).toLocaleDateString('sr-RS')}
        </p>
        <label className="btn btn-secondary">
          {uploading ? 'Šaljem...' : 'Promeni sliku'}
          <input type="file" accept={IMAGE_TYPES.join(',')} onChange={onChange} disabled={uploading} hidden />
        </label>
        {error && <p className="error">{error}</p>}
      </div>
    </div>
  )
}

function ProfileForm({ user, onUpdated }) {
  const [form, setForm] = useState(() =>
    Object.fromEntries(PROFILE_FIELDS.map((field) => [field, user[field] ?? ''])),
  )
  const [errors, setErrors] = useState({})
  const [message, setMessage] = useState({ type: '', text: '' })
  const [saving, setSaving] = useState(false)

  const onChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const onSubmit = async (e) => {
    e.preventDefault()
    setMessage({ type: '', text: '' })
    const clientErrors = validateProfile(form)
    setErrors(clientErrors)
    if (Object.keys(clientErrors).length > 0) return

    setSaving(true)
    try {
      await updateProfile(form)
      await onUpdated()
      setMessage({ type: 'success', text: 'Podaci su sačuvani.' })
    } catch (err) {
      const { fields, message: text } = readError(err)
      setErrors(fields)
      setMessage({ type: 'error', text })
    } finally {
      setSaving(false)
    }
  }

  const props = { form, errors, onChange }
  return (
    <form className="form section" onSubmit={onSubmit} noValidate>
      <h2>Lični podaci</h2>
      {message.text && <p className={message.type}>{message.text}</p>}

      <FormField label="Ime" name="first_name" {...props} />
      <FormField label="Prezime" name="last_name" {...props} />
      <FormField label="Email" name="email" type="email" {...props} />
      <FormField label="Datum rođenja" name="date_of_birth" type="date" max={TODAY} {...props} />

      <div className="field">
        <label htmlFor="gender">Pol</label>
        <select id="gender" name="gender" value={form.gender} onChange={onChange}>
          <option value="female">Žensko</option>
          <option value="male">Muško</option>
        </select>
        {errors.gender && <span className="field-error">{errors.gender}</span>}
      </div>

      <FormField label="Država" name="country" {...props} />
      <FormField label="Ulica" name="street" {...props} />
      <FormField label="Broj" name="street_number" {...props} />

      <button className="btn" type="submit" disabled={saving}>
        {saving ? 'Čuvam...' : 'Sačuvaj izmene'}
      </button>
    </form>
  )
}

const EMPTY_PASSWORDS = { current_password: '', new_password: '', new_password_confirm: '' }

function PasswordForm() {
  const [form, setForm] = useState(EMPTY_PASSWORDS)
  const [errors, setErrors] = useState({})
  const [message, setMessage] = useState({ type: '', text: '' })
  const [saving, setSaving] = useState(false)

  const onChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const onSubmit = async (e) => {
    e.preventDefault()
    setMessage({ type: '', text: '' })
    const clientErrors = {}
    if (!form.current_password) clientErrors.current_password = 'Unesi trenutnu lozinku.'
    const newError = validatePassword(form.new_password)
    if (newError) clientErrors.new_password = newError
    if (form.new_password !== form.new_password_confirm) {
      clientErrors.new_password_confirm = 'Lozinke se ne poklapaju.'
    }
    setErrors(clientErrors)
    if (Object.keys(clientErrors).length > 0) return

    setSaving(true)
    try {
      await changePassword(form.current_password, form.new_password)
      setForm(EMPTY_PASSWORDS)
      setMessage({ type: 'success', text: 'Lozinka je promenjena.' })
    } catch (err) {
      const { fields, message: text } = readError(err)
      setErrors(fields)
      setMessage({ type: 'error', text })
    } finally {
      setSaving(false)
    }
  }

  const props = { form, errors, onChange }
  return (
    <form className="form section" onSubmit={onSubmit} noValidate>
      <h2>Promena lozinke</h2>
      {message.text && <p className={message.type}>{message.text}</p>}
      <FormField label="Trenutna lozinka" name="current_password" type="password" {...props} />
      <FormField label="Nova lozinka" name="new_password" type="password" {...props} />
      <FormField label="Ponovi novu lozinku" name="new_password_confirm" type="password" {...props} />
      <button className="btn" type="submit" disabled={saving}>
        {saving ? 'Čuvam...' : 'Promeni lozinku'}
      </button>
    </form>
  )
}

export default function ProfilePage() {
  const { user, refreshUser } = useAuth()

  return (
    <div>
      <ProfileImage user={user} onUpdated={refreshUser} />
      {/* B3 (Nina): dugme "Postani autor" ide ovde, samo kad je user.role === 'angler' */}
      <RoleRequestPanel />
      <ProfileForm user={user} onUpdated={refreshUser} />
      <PasswordForm />
    </div>
  )
}