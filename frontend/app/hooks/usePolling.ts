import { useEffect, useRef, useCallback, useState } from 'react'

interface PollingConfig {
  interval: number
  enabled: boolean
  immediate?: boolean
  maxRetries?: number
  backoffMultiplier?: number
}

interface PollingState {
  isPolling: boolean
  lastPollTime: Date | null
  errorCount: number
  nextRetryIn: number | null
}

interface UsePollingReturn {
  state: PollingState
  startPolling: () => void
  stopPolling: () => void
  resetErrors: () => void
}

/**
 * Generic polling hook that handles polling logic with error recovery
 * @param pollFn Function to call on each poll
 * @param config Polling configuration
 * @returns Polling control methods and state
 */
export function usePolling(
  pollFn: () => Promise<void>,
  config: PollingConfig
): UsePollingReturn {
  const {
    interval,
    enabled,
    immediate = false,
    maxRetries = 3,
    backoffMultiplier = 2
  } = config

  const [state, setState] = useState<PollingState>({
    isPolling: false,
    lastPollTime: null,
    errorCount: 0,
    nextRetryIn: null
  })

  const timerRef = useRef<NodeJS.Timeout | null>(null)
  const isPollingRef = useRef(false)
  const errorCountRef = useRef(0)

  const clearTimer = useCallback(() => {
    if (timerRef.current) {
      clearTimeout(timerRef.current)
      timerRef.current = null
    }
  }, [])

  const calculateBackoffDelay = useCallback((errorCount: number) => {
    return interval * Math.pow(backoffMultiplier, Math.min(errorCount, 5))
  }, [interval, backoffMultiplier])

  const executePoll = useCallback(async () => {
    if (!isPollingRef.current) return

    try {
      await pollFn()

      // Reset error count on successful poll
      errorCountRef.current = 0
      setState(prev => ({
        ...prev,
        lastPollTime: new Date(),
        errorCount: 0,
        nextRetryIn: null
      }))

      // Schedule next poll if still enabled
      if (isPollingRef.current) {
        timerRef.current = setTimeout(executePoll, interval)
      }
    } catch (error) {
      errorCountRef.current += 1
      const newErrorCount = errorCountRef.current

      console.warn(`Polling failed (attempt ${newErrorCount}):`, error)

      setState(prev => ({
        ...prev,
        errorCount: newErrorCount,
        nextRetryIn: null
      }))

      // Only retry if we haven't exceeded max retries and polling is still enabled
      if (newErrorCount < maxRetries && isPollingRef.current) {
        const backoffDelay = calculateBackoffDelay(newErrorCount)

        setState(prev => ({
          ...prev,
          nextRetryIn: Date.now() + backoffDelay
        }))

        timerRef.current = setTimeout(executePoll, backoffDelay)
      } else {
        // Max retries exceeded, stop polling
        isPollingRef.current = false
        setState(prev => ({
          ...prev,
          isPolling: false,
          nextRetryIn: null
        }))
      }
    }
  }, [pollFn, interval, maxRetries, calculateBackoffDelay])

  const startPolling = useCallback(() => {
    if (isPollingRef.current) return

    isPollingRef.current = true
    setState(prev => ({
      ...prev,
      isPolling: true
    }))

    if (immediate) {
      executePoll()
    } else {
      timerRef.current = setTimeout(executePoll, interval)
    }
  }, [executePoll, immediate, interval])

  const stopPolling = useCallback(() => {
    isPollingRef.current = false
    clearTimer()
    setState(prev => ({
      ...prev,
      isPolling: false,
      nextRetryIn: null
    }))
  }, [clearTimer])

  const resetErrors = useCallback(() => {
    errorCountRef.current = 0
    setState(prev => ({
      ...prev,
      errorCount: 0,
      nextRetryIn: null
    }))
  }, [])

  // Start/stop polling based on enabled flag
  useEffect(() => {
    if (enabled) {
      startPolling()
    } else {
      stopPolling()
    }

    return () => {
      stopPolling()
    }
  }, [enabled, startPolling, stopPolling])

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      clearTimer()
      isPollingRef.current = false
    }
  }, [clearTimer])

  return {
    state,
    startPolling,
    stopPolling,
    resetErrors
  }
}