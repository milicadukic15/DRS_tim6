import { useEffect, useState } from 'react'
import { getHealth } from '../api/health'

export default function HomePage() {
  const [status, setStatus] = useState(null)
  const [error, setError] = useState(null)

  useEffect(() => {
    getHealth()
      .then(setStatus)
      .catch((err) => {
        // 503 i dalje vraca JSON sa stanjem servisa
        if (err.response?.data) setStatus(err.response.data)
        else setError('Engine nije dostupan')
      })
  }, [])

  return (
    <div>
      <h1>Ribolovne lokacije</h1>
      <h2>Stanje sistema</h2>
      {error && <p className="error">{error}</p>}
      {status && (
        <ul>
          {Object.entries(status).map(([name, value]) => (
            <li key={name}>
              <strong>{name}:</strong> {value}
            </li>
          ))}
        </ul>
      )}
      {!status && !error && <p>Proveravam...</p>}
    </div>
  )
}