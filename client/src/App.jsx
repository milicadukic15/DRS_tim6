import { Link, Route, Routes, useNavigate } from 'react-router-dom'
import ProtectedRoute from './components/ProtectedRoute.jsx'
import { ROLE_LABELS } from './constants'
import { useAuth } from './context/AuthContext.jsx'
import FavoritesPage from './pages/FavoritesPage.jsx'
import HomePage from './pages/HomePage.jsx'
import LocationDetailPage from './pages/LocationDetailPage.jsx'
import LocationFormPage from './pages/LocationFormPage.jsx'
import LocationsPage from './pages/LocationsPage.jsx'
import LoginPage from './pages/LoginPage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'
import ProfilePage from './pages/ProfilePage.jsx'
import RegisterPage from './pages/RegisterPage.jsx'
import AdminPage from './pages/AdminPage.jsx'

function Nav() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const onLogout = async () => {
    await logout()
    navigate('/login')
  }

  return (
    <nav className="nav">
      <Link to="/">Početna</Link>
      <Link to="/locations">Lokacije</Link>
      {user && <Link to="/favorites">Moje omiljene</Link>}
      {user?.role === 'admin' && <Link to="/admin">Admin</Link>}
      <span className="nav-spacer" />
      {user ? (
        <>
          <Link to="/profile">
            {user.first_name} ({ROLE_LABELS[user.role]})
          </Link>
          <button className="nav-btn" onClick={onLogout}>
            Odjava
          </button>
        </>
      ) : (
        <>
          <Link to="/login">Prijava</Link>
          <Link to="/register">Registracija</Link>
        </>
      )}
    </nav>
  )
}

// Zasticene rute, npr:
//   <Route path="/admin" element={<ProtectedRoute roles={['admin']}><AdminPage /></ProtectedRoute>} />
//   <Route path="/locations/new" element={<ProtectedRoute roles={['author']}><LocationFormPage /></ProtectedRoute>} />
export default function App() {
  return (
    <>
      <Nav />
      <main className="container">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/locations" element={<LocationsPage />} />
          <Route
            path="/locations/new"
            element={
              <ProtectedRoute roles={['author']}>
                <LocationFormPage />
              </ProtectedRoute>
            }
          />
          <Route path="/locations/:id" element={<LocationDetailPage />} />
          <Route
            path="/locations/:id/edit"
            element={
              <ProtectedRoute>
                <LocationFormPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/favorites"
            element={
              <ProtectedRoute>
                <FavoritesPage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/profile"
            element={
              <ProtectedRoute>
                <ProfilePage />
              </ProtectedRoute>
            }
          />
          <Route
            path="/admin"
            element={
              <ProtectedRoute roles={['admin']}>
                <AdminPage />
              </ProtectedRoute>
            }
          />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </main>
    </>
  )
}