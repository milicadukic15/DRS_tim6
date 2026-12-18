import { useState } from 'react'
import { Link } from 'react-router-dom'
import { register } from '../api/auth'
import { TODAY, validatePassword, validateProfile } from '../utils/userValidation'

const EMPTY = {
  first_name: '', last_name: '', email: '', password: '', password_confirm: '',
  date_of_birth: '', gender: '', country: '', street: '', street_number: '',
}

function validate(f) {
  const e = validateProfile(f)
  const passwordError = validatePassword(f.password)
  if (passwordError) e.password = passwordError
  if (f.password !== f.password_confirm) e.password_confirm = 'Lozinke se ne poklapaju.'
  return e
}

function Field({ label, name, type = 'text', form, errors, onChange, ...rest }) {
  return (
    <div className="field">
      <label htmlFor={name}>{label}</label>
      <input id={name} name={name} type={type} value={form[name]} onChange={onChange} {...rest} />
      {errors[name] && <span className="field-error">{errors[name]}</span>}
    </div>
  )
}

export default function RegisterPage() {
  const [form, setForm] = useState(EMPTY)
  const [errors, setErrors] = useState({})
  const [formError, setFormError] = useState('')
  const [loading, setLoading] = useState(false)
  const [done, setDone] = useState(false)

  const onChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const onSubmit = async (e) => {
    e.preventDefault()
    setFormError('')
    const clientErrors = validate(form)
    setErrors(clientErrors)
    if (Object.keys(clientErrors).length > 0) return

    const { password_confirm: _confirm, ...payload } = form // eslint: _ znaci "namerno se ne koristi"
    setLoading(true)
    try {
      await register(payload)
      setDone(true)
    } catch (err) {
      const data = err.response?.data
      if (data) {
        setErrors(data.fields || {})
        setFormError(data.error || 'Registracija nije uspela.')
      } else {
        setFormError('Server nije dostupan.')
      }
    } finally {
      setLoading(false)
    }
  }

  if (done) {
    return (
      <div className="form">
        <h1>Nalog je napravljen</h1>
        <p className="success">Registracija je uspela. Sada možeš da se prijaviš.</p>
        <Link to="/login">Idi na prijavu</Link>
      </div>
    )
  }

  const props = { form, errors, onChange }
  return (
    <form className="form" onSubmit={onSubmit} noValidate>
      <h1>Registracija</h1>
      {formError && <p className="error">{formError}</p>}

      <Field label="Ime" name="first_name" {...props} />
      <Field label="Prezime" name="last_name" {...props} />
      <Field label="Email" name="email" type="email" {...props} />
      <Field label="Lozinka" name="password" type="password" {...props} />
      <Field label="Ponovi lozinku" name="password_confirm" type="password" {...props} />
      <Field label="Datum rođenja" name="date_of_birth" type="date" max={TODAY} {...props} />

      <div className="field">
        <label htmlFor="gender">Pol</label>
        <select id="gender" name="gender" value={form.gender} onChange={onChange}>
          <option value="">Izaberi...</option>
          <option value="female">Žensko</option>
          <option value="male">Muško</option>
        </select>
        {errors.gender && <span className="field-error">{errors.gender}</span>}
      </div>

      <Field label="Država" name="country" {...props} />
      <Field label="Ulica" name="street" {...props} />
      <Field label="Broj" name="street_number" {...props} />

      <button className="btn" type="submit" disabled={loading}>
        {loading ? 'Šaljem...' : 'Registruj se'}
      </button>
    </form>
  )
}