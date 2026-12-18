import { Navigate, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

// Upotreba u App.jsx:
//   <ProtectedRoute>...</ProtectedRoute>                    bilo ko prijavljen
//   <ProtectedRoute roles={['author']}>...</ProtectedRoute>  samo autori
//   <ProtectedRoute roles={['admin']}>...</ProtectedRoute>   samo admin
export default function ProtectedRoute({ roles, children }) {
  const { user, loading } = useAuth()
  const location = useLocation()

  if (loading) return <p>Učitavam...</p>
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />
  if (roles && !roles.includes(user.role)) {
    return <p className="error">Nemaš dozvolu za ovu stranicu.</p>
  }
  return children
}