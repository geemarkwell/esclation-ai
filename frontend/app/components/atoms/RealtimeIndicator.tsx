interface RealtimeIndicatorProps {
  isActive: boolean
  pollingState: {
    isPolling: boolean
    lastPollTime: Date | null
    errorCount: number
    nextRetryIn: number | null
  }
  onToggle?: (enabled: boolean) => void
  className?: string
}

export function RealtimeIndicator({
  isActive,
  pollingState,
  onToggle,
  className = ''
}: RealtimeIndicatorProps) {
  const { isPolling, lastPollTime, errorCount, nextRetryIn } = pollingState

  const getStatusInfo = () => {
    if (!isActive) {
      return {
        color: 'text-gray-500',
        bgColor: 'bg-gray-100',
        dot: 'bg-gray-400',
        text: 'Real-time updates disabled'
      }
    }

    if (errorCount > 0) {
      const retryText = nextRetryIn
        ? `Retrying in ${Math.ceil((nextRetryIn - Date.now()) / 1000)}s`
        : 'Connection failed'

      return {
        color: 'text-red-600',
        bgColor: 'bg-red-50',
        dot: 'bg-red-500',
        text: retryText
      }
    }

    if (isPolling) {
      return {
        color: 'text-green-600',
        bgColor: 'bg-green-50',
        dot: 'bg-green-500 animate-pulse',
        text: 'Live updates active'
      }
    }

    return {
      color: 'text-orange-600',
      bgColor: 'bg-orange-50',
      dot: 'bg-orange-500',
      text: 'Updates paused'
    }
  }

  const statusInfo = getStatusInfo()
  const lastUpdateText = lastPollTime
    ? `Last updated ${new Date(lastPollTime).toLocaleTimeString()}`
    : 'Never updated'

  return (
    <div className={`inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-medium ${statusInfo.bgColor} ${statusInfo.color} ${className}`}>
      <div className={`w-2 h-2 rounded-full ${statusInfo.dot}`} />

      <span className="font-medium">{statusInfo.text}</span>

      {lastPollTime && isActive && errorCount === 0 && (
        <span className="text-xs opacity-75">
          • {lastUpdateText}
        </span>
      )}

      {onToggle && (
        <button
          onClick={() => onToggle(!isActive)}
          className="ml-1 hover:opacity-75 transition-opacity"
          title={isActive ? 'Disable real-time updates' : 'Enable real-time updates'}
        >
          {isActive ? (
            <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 9v6m4-6v6m7-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          ) : (
            <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14.828 14.828a4 4 0 01-5.656 0M9 10h1m4 0h1m-6 4h1m4 0h1m-7-7h1m6 0h1M9 5h1m4 0h1m-6 7a9 9 0 1018 0 9 9 0 00-18 0z" />
            </svg>
          )}
        </button>
      )}
    </div>
  )
}