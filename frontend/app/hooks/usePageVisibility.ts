import { useState, useEffect } from 'react'

/**
 * Hook to track page visibility using the Page Visibility API
 * Useful for pausing polling or other activities when the tab is not visible
 */
export function usePageVisibility(): boolean {
  // Initialize as visible for SSR, will be updated on client
  const [isVisible, setIsVisible] = useState(true)

  useEffect(() => {
    // Only run on client side
    if (typeof document === 'undefined') return

    // Set initial state based on actual document visibility
    setIsVisible(!document.hidden)

    const handleVisibilityChange = () => {
      setIsVisible(!document.hidden)
    }

    document.addEventListener('visibilitychange', handleVisibilityChange)

    return () => {
      document.removeEventListener('visibilitychange', handleVisibilityChange)
    }
  }, [])

  return isVisible
}