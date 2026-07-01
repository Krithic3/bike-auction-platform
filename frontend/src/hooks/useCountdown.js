import { useEffect, useState } from 'react'
import { getTimeRemaining } from '@/lib/utils'

export function useCountdown(endTime, active = true) {
  const [time, setTime] = useState(() => getTimeRemaining(endTime))

  useEffect(() => {
    if (!active || !endTime) return

    const interval = setInterval(() => {
      setTime(getTimeRemaining(endTime))
    }, 1000)

    return () => clearInterval(interval)
  }, [endTime, active])

  return time
}
