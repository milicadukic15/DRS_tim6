import { Link } from 'react-router-dom'

export default function NotFoundPage() {
  return (
    <div>
      <h1>Stranica ne postoji</h1>
      <Link to="/">Nazad na pocetnu</Link>
    </div>
  )
}