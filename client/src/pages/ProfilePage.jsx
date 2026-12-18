import { useAuth } from '../context/AuthContext'
import { ROLE_LABELS } from '../constants'

export default function ProfilePage() {
  const { user } = useAuth()
  return (
    <div>
      <h1>Moj profil</h1>
      <p>
        {user.first_name} {user.last_name} ({user.email})
      </p>
      <p>Uloga: {ROLE_LABELS[user.role]}</p>
    </div>
  )
}