const HIDDEN_TIMEOUT = 60_000

export function useEventViewers(eventId: MaybeRefOrGetter<number>) {
  const viewers = ref(0)
  let source: EventSource | null = null
  let hiddenTimer: ReturnType<typeof setTimeout> | undefined

  function close() {
    source?.close()
    source = null
  }

  function connect() {
    if (source && source.readyState !== EventSource.CLOSED) return
    source = new EventSource(`/api/live/events/${toValue(eventId)}/viewers`)
    source.addEventListener('viewers', (message) => {
      const data = JSON.parse(message.data) as { viewers: number }
      viewers.value = data.viewers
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

  onMounted(() => {
    connect()
    document.addEventListener('visibilitychange', visibilityChanged)
  })
  onBeforeUnmount(() => {
    clearTimeout(hiddenTimer)
    close()
    document.removeEventListener('visibilitychange', visibilityChanged)
  })

  return readonly(viewers)
}
