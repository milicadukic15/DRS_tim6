import { useState } from 'react'
import { Link, Navigate, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function LoginPage() {
  const { user, login } = useAuth()
  const location = useLocation()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  // Posle uspesne prijave (ili ako je vec prijavljen) vraca na stranicu sa koje je dosao
  if (user) return <Navigate to={location.state?.from || '/'} replace />

  const onSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (!email.trim() || !password) {
      setError('Email i lozinka su obavezni.')
      return
    }
    setLoading(true)
    try {
      await login(email.trim(), password)
    } catch (err) {
      setError(err.response?.data?.error || 'Server nije dostupan.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <form className="form" onSubmit={onSubmit} noValidate>
      <h1>Prijava</h1>
      {error && <p className="error">{error}</p>}

      <div className="field">
        <label htmlFor="email">Email</label>
        <input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} />
      </div>
      <div className="field">
        <label htmlFor="password">Lozinka</label>
        <input id="password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
      </div>

      <button className="btn" type="submit" disabled={loading}>
        {loading ? 'Prijavljujem...' : 'Prijavi se'}
      </button>
      <p>
        Nemaš nalog? <Link to="/register">Registruj se</Link>
      </p>
    </form>
  )
}