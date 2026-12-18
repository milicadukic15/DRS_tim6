import { useEffect, useState } from 'react'
import useSocket from '../hooks/useSocket'

// Privremena stranica za proveru WebSocket-a (B1). Brise se kad B4 bude gotov.
export default function SocketTestPage() {
  const { socket, connected } = useSocket()
  const [events, setEvents] = useState([])

  useEffect(() => {
    const log = (name) => (data) =>
      setEvents((prev) => [...prev, `${name}: ${JSON.stringify(data)}`])
    const onConnected = log('connected')
    const onJoined = log('location_joined')
    socket.on('connected', onConnected)
    socket.on('location_joined', onJoined)
    return () => {
      socket.off('connected', onConnected)
      socket.off('location_joined', onJoined)
    }
  }, [socket])

  return (
    <div>
      <h1>WebSocket test</h1>
      <p>
        Status: <strong>{connected ? 'povezan' : 'nije povezan'}</strong>
      </p>
      <button onClick={() => socket.emit('join_location', { location_id: 1 })}>
        Pridruzi se lokaciji 1
      </button>
      <ul>
        {events.map((e, i) => (
          <li key={i}>{e}</li>
        ))}
      </ul>
    </div>
  )
}