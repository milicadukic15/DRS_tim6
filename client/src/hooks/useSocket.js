import { useEffect, useMemo, useState } from 'react'
import { io } from 'socket.io-client'

// Adresa engine servera bez /api (WebSocket ide na koren servera).
const SOCKET_URL = import.meta.env.VITE_SOCKET_URL || 'http://localhost:5000'

// Jedna zajednicka konekcija za celu aplikaciju.
// Nova konekcija se pravi samo kad se promeni token (prijava / odjava).
let socket = null
let socketToken = null

function getSocket(token) {
  if (socket && socketToken !== token) {
    socket.disconnect()
    socket = null
  }
  if (!socket) {
    socketToken = token
    socket = io(SOCKET_URL, {
      auth: token ? { token } : {},
      autoConnect: false,
    })
  }
  return socket
}

/**
 * useSocket(token) -> { socket, connected }
 *
 * Primer (u komponenti):
 *   const { socket, connected } = useSocket(token)
 *   useEffect(() => {
 *     const onEvent = (data) => { ... }
 *     socket.on('role_request_created', onEvent)
 *     return () => socket.off('role_request_created', onEvent)
 *   }, [socket])
 *
 * token je JWT iz AuthContext-a (A3). Bez tokena konekcija je anonimna.
 */
export default function useSocket(token = null) {
  const socketInstance = useMemo(() => getSocket(token), [token])
  const [connected, setConnected] = useState(() => socketInstance.connected)

  useEffect(() => {
    const onConnect = () => setConnected(true)
    const onDisconnect = () => setConnected(false)
    socketInstance.on('connect', onConnect)
    socketInstance.on('disconnect', onDisconnect)
    if (!socketInstance.connected) socketInstance.connect()
    return () => {
      socketInstance.off('connect', onConnect)
      socketInstance.off('disconnect', onDisconnect)
    }
  }, [socketInstance])

  return { socket: socketInstance, connected }
}