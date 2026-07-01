import { useEffect, useRef, useState } from 'react'
import { io } from 'socket.io-client'

const WS_URL = import.meta.env.VITE_WS_URL || 'http://localhost:8000/ws'

export function useSocket(auctionId) {
  const socketRef = useRef(null)
  const [connected, setConnected] = useState(false)
  const [lastBid, setLastBid] = useState(null)
  const [auctionUpdate, setAuctionUpdate] = useState(null)

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    const socket = io(WS_URL, {
      auth: { token },
      transports: ['websocket', 'polling'],
    })

    socketRef.current = socket

    socket.on('connect', () => {
      setConnected(true)
      if (auctionId) {
        socket.emit('join_auction', { auction_id: auctionId })
      }
    })

    socket.on('disconnect', () => setConnected(false))

    socket.on('bid_update', (data) => {
      setLastBid(data)
    })

    socket.on('auction_update', (data) => {
      setAuctionUpdate(data)
    })

    return () => {
      if (auctionId) {
        socket.emit('leave_auction', { auction_id: auctionId })
      }
      socket.disconnect()
    }
  }, [auctionId])

  return { socket: socketRef.current, connected, lastBid, auctionUpdate }
}
