import type { SeatsUpdate } from '~/types/api'

const HIDDEN_TIMEOUT = 60_000

export default defineNuxtPlugin(() => {
  const live = useLiveSeats()
  const statuses = useLiveStatuses()
  const connection = useLiveConnection()
  const eventsRevision = useEventsRevision()

  let source: EventSource | null = null
  let hiddenTimer: ReturnType<typeof setTimeout> | undefined

  function apply(item: SeatsUpdate) {
    live.value[item.event_id] = item.free_seats
    statuses.value[item.event_id] = item.status
  }

  function close() {
    source?.close()
    source = null
    connection.value = 'reconnecting'
  }

  function connect() {
    if (source && source.readyState !== EventSource.CLOSED) return
    connection.value = 'reconnecting'
    source = new EventSource('/api/live/seats')

    source.addEventListener('open', () => {
      connection.value = source?.readyState === EventSource.OPEN ? 'connected' : 'reconnecting'
    })
    source.addEventListener('error', () => {
      connection.value = source?.readyState === EventSource.OPEN ? 'connected' : 'reconnecting'
    })
    source.addEventListener('snapshot', (message) => {
      const items: SeatsUpdate[] = JSON.parse(message.data)
      live.value = Object.fromEntries(items.map(item => [item.event_id, item.free_seats]))
      for (const item of items) statuses.value[item.event_id] = item.status
    })
    source.addEventListener('seats', (message) => {
      apply(JSON.parse(message.data) as SeatsUpdate)
      eventsRevision.value++
    })
  }

  function visibilityChanged() {
    clearTimeout(hiddenTimer)
    if (document.visibilityState === 'hidden') {
      hiddenTimer = setTimeout(close, HIDDEN_TIMEOUT)
    }
    else {
      connect()
    }
  }

  onNuxtReady(() => {
    connect()
    document.addEventListener('visibilitychange', visibilityChanged)
  })
})
