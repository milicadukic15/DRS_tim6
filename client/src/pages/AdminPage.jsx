import { useEffect, useState } from 'react'
import {
  approveRoleRequest, deleteUser, getRoleRequests, getUsers, rejectRoleRequest,
} from '../api/admin'
import { TOKEN_KEY } from '../api/client'
import { ROLE_LABELS } from '../constants'
import { useAuth } from '../context/AuthContext'
import useSocket from '../hooks/useSocket'

const STATUS_LABELS = { pending: 'Na čekanju', approved: 'Odobren', rejected: 'Odbijen' }
const formatDate = (iso) => (iso ? new Date(iso + 'Z').toLocaleString('sr-RS') : '')

// Dodaje ili menja zahtev u listi (po id-ju), najnoviji idu prvi
function upsert(list, item) {
  const exists = list.some((r) => r.id === item.id)
  return exists ? list.map((r) => (r.id === item.id ? item : r)) : [item, ...list]
}

function RequestRow({ request, onDecided, onError }) {
  const [rejecting, setRejecting] = useState(false)
  const [reason, setReason] = useState('')
  const [reasonError, setReasonError] = useState('')
  const [busy, setBusy] = useState(false)

  const run = async (action) => {
    setBusy(true)
    try {
      onDecided(await action())
    } catch (err) {
      onError(err.response?.data?.error || 'Server nije dostupan.')
    } finally {
      setBusy(false)
    }
  }

  const onReject = async () => {
    if (!reason.trim()) {
      setReasonError('Razlog odbijanja je obavezan.')
      return
    }
    setReasonError('')
    await run(() => rejectRoleRequest(request.id, reason.trim()))
  }

  const pending = request.status === 'pending'
  return (
    <tr>
      <td>
        {request.user?.first_name} {request.user?.last_name}
        <br />
        <small>{request.user?.email}</small>
      </td>
      <td>{formatDate(request.created_at)}</td>
      <td>
        {STATUS_LABELS[request.status]}
        {request.status === 'rejected' && (
          <>
            <br />
            <small>Razlog: {request.rejection_reason}</small>
          </>
        )}
      </td>
      <td>
        {pending && !rejecting && (
          <>
            <button className="btn" disabled={busy} onClick={() => run(() => approveRoleRequest(request.id))}>
              Odobri
            </button>{' '}
            <button className="btn btn-secondary" disabled={busy} onClick={() => setRejecting(true)}>
              Odbij
            </button>
          </>
        )}
        {pending && rejecting && (
          <div>
            <textarea
              rows={3}
              placeholder="Razlog odbijanja (obavezno)"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              maxLength={1000}
            />
            {reasonError && <p className="error">{reasonError}</p>}
            <button className="btn" disabled={busy} onClick={onReject}>
              Potvrdi odbijanje
            </button>{' '}
            <button className="btn btn-secondary" disabled={busy} onClick={() => setRejecting(false)}>
              Otkaži
            </button>
          </div>
        )}
      </td>
    </tr>
  )
}

export default function AdminPage() {
  const { user: me } = useAuth()
  const { socket, connected } = useSocket(localStorage.getItem(TOKEN_KEY))
  const [requests, setRequests] = useState([])
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  // Pocetno ucitavanje; i posle svakog ponovnog povezivanja, da se ne izgubi nijedan dogadjaj
  useEffect(() => {
    let active = true
    const load = () =>
      Promise.all([getRoleRequests(), getUsers()])
        .then(([reqs, usrs]) => {
          if (!active) return
          setRequests(reqs)
          setUsers(usrs)
          setError('')
        })
        .catch((err) => {
          if (active) setError(err.response?.data?.error || 'Podatke nije moguće učitati.')
        })
        .finally(() => {
          if (active) setLoading(false)
        })

    load()
    socket.io.on('reconnect', load)
    return () => {
      active = false
      socket.io.off('reconnect', load)
    }
  }, [socket])

  // Zahtevi uzivo
  useEffect(() => {
    const onCreated = (r) => {
      setRequests((list) => upsert(list, r))
      getUsers().then(setUsers).catch(() => {})
    }
    const onUpdated = (r) => {
      setRequests((list) => upsert(list, r))
      getUsers().then(setUsers).catch(() => {})
    }
    socket.on('role_request_created', onCreated)
    socket.on('role_request_updated', onUpdated)
    return () => {
      socket.off('role_request_created', onCreated)
      socket.off('role_request_updated', onUpdated)
    }
  }, [socket])

  const onDecided = (updated) => {
    setRequests((list) => upsert(list, updated))
    getUsers().then(setUsers).catch(() => {})
  }

  const onDelete = async (u) => {
    if (!window.confirm(`Obrisati nalog ${u.email}? Ovo se ne može poništiti.`)) return
    try {
      await deleteUser(u.id)
      setUsers((list) => list.filter((x) => x.id !== u.id))
      setRequests((list) => list.filter((r) => r.user_id !== u.id))
    } catch (err) {
      setError(err.response?.data?.error || 'Server nije dostupan.')
    }
  }

  if (loading) return <p>Učitavam...</p>

  const pendingCount = requests.filter((r) => r.status === 'pending').length

  return (
    <div>
      <h1>Admin panel</h1>
      {error && <p className="error">{error}</p>}
      <p>
        <small>{connected ? 'Uživo: povezano' : 'Uživo: nije povezano'}</small>
      </p>

      <section className="section">
        <h2>Zahtevi za ulogu autora ({pendingCount} na čekanju)</h2>
        {requests.length === 0 ? (
          <p>Nema zahteva.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Korisnik</th>
                <th>Poslato</th>
                <th>Status</th>
                <th>Akcije</th>
              </tr>
            </thead>
            <tbody>
              {requests.map((r) => (
                <RequestRow key={r.id} request={r} onDecided={onDecided} onError={setError} />
              ))}
            </tbody>
          </table>
        )}
      </section>

      <section className="section">
        <h2>Korisnici ({users.length})</h2>
        <table>
          <thead>
            <tr>
              <th>Ime i prezime</th>
              <th>Email</th>
              <th>Uloga</th>
              <th>Član od</th>
              <th />
            </tr>
          </thead>
          <tbody>
            {users.map((u) => (
              <tr key={u.id}>
                <td>
                  {u.first_name} {u.last_name}
                </td>
                <td>{u.email}</td>
                <td>{ROLE_LABELS[u.role]}</td>
                <td>{formatDate(u.created_at)}</td>
                <td>
                  {u.id !== me.id && (
                    <button className="btn btn-secondary" onClick={() => onDelete(u)}>
                      Obriši
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  )
}