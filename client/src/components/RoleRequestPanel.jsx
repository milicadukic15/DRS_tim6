import { useEffect, useState } from 'react'
import { createRoleRequest, getMyRoleRequest } from '../api/roleRequests'
import { useAuth } from '../context/AuthContext'

const formatDate = (iso) => new Date(iso + 'Z').toLocaleString('sr-RS')

// Deo stranice profila: "Postani autor" + status zahteva (B3).
// Upotreba: <RoleRequestPanel /> u ProfilePage.jsx
export default function RoleRequestPanel() {
  const { user, refreshUser } = useAuth()
  const [request, setRequest] = useState(null)
  const [loading, setLoading] = useState(true)
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')

  const isAngler = user.role === 'angler'

  useEffect(() => {
    if (!isAngler) return
    getMyRoleRequest()
      .then((data) => {
        setRequest(data)
        // Admin je odobrio zahtev, a klijent jos vidi staru ulogu -> osvezi korisnika
        if (data?.status === 'approved') refreshUser().catch(() => {})
      })
      .catch(() => setError('Status zahteva nije moguće učitati.'))
      .finally(() => setLoading(false))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isAngler])

  const onSend = async () => {
    setError('')
    setSending(true)
    try {
      setRequest(await createRoleRequest())
    } catch (err) {
      setError(err.response?.data?.error || 'Server nije dostupan.')
    } finally {
      setSending(false)
    }
  }

  if (user.role === 'admin') return null
  if (user.role === 'author') {
    return <p className="success">Imaš ulogu autora, možeš da objavljuješ lokacije.</p>
  }
  if (loading) return <p>Učitavam status zahteva...</p>

  const pending = request?.status === 'pending'
  const rejected = request?.status === 'rejected'

  return (
    <section>
      <h2>Uloga autora</h2>
      {error && <p className="error">{error}</p>}

      {pending && (
        <p>
          Zahtev za ulogu autora je poslat {formatDate(request.created_at)} i čeka odluku
          administratora.
        </p>
      )}

      {rejected && (
        <div>
          <p className="error">
            Tvoj zahtev je odbijen ({formatDate(request.decided_at)}).
            <br />
            Razlog: {request.rejection_reason}
          </p>
          <p>Možeš da pošalješ novi zahtev.</p>
        </div>
      )}

      {!pending && (
        <button className="btn" onClick={onSend} disabled={sending}>
          {sending ? 'Šaljem...' : rejected ? 'Pošalji novi zahtev' : 'Postani autor'}
        </button>
      )}
    </section>
  )
}