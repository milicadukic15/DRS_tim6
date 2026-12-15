import { Link, Route, Routes } from 'react-router-dom'
import HomePage from './pages/HomePage.jsx'
import NotFoundPage from './pages/NotFoundPage.jsx'

// Svaka celina dodaje svoje rute ovde, npr:
//   <Route path="/login" element={<LoginPage />} />                (A - Milica)
//   <Route path="/locations/:id" element={<LocationPage />} />     (C - Jovana)
export default function App() {
  return (
    <>
      <nav className="nav">
        <Link to="/">Pocetna</Link>
      </nav>
      <main className="container">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </main>
    </>
  )
}