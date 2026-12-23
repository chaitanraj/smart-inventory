import { useEffect, useEffectEvent, useState } from 'react'
import { WS_URL } from './api.js'

export function useLiveUpdates(onEvent) {
  const [status, setStatus] = useState('reconnecting')
  const handleEvent = useEffectEvent(onEvent)

  useEffect(() => {
    let socket
    let timer

    function connect() {
      socket = new WebSocket(WS_URL)
      socket.onopen = () => {
        setStatus('live')
        handleEvent('connected')
      }
      socket.onmessage = (message) => {
        const data = JSON.parse(message.data)
        handleEvent(data.event)
      }
      socket.onclose = () => {
        setStatus('reconnecting')
        timer = setTimeout(connect, 2000)
      }
    }

    connect()

    return () => {
      clearTimeout(timer)
      socket.onclose = null
      socket.close()
    }
  }, [])

  return status
}
