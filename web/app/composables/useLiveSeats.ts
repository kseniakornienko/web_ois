import type { MaybeRefOrGetter } from 'vue'
import type { EventItem } from '~/types/api'

export const useLiveSeats = () => useState<Record<number, number>>('live-seats', () => ({}))
export const useLiveStatuses = () => useState<Record<number, string>>('live-statuses', () => ({}))
export const useLiveConnection = () => useState<'connected' | 'reconnecting'>('live-connection', () => 'reconnecting')
export const useEventsRevision = () => useState<number>('events-revision', () => 0)

export function useFreeSeats(event: MaybeRefOrGetter<Pick<EventItem, 'id' | 'free_seats'>>) {
    const live = useLiveSeats()
    return computed(() => {
        const { id, free_seats } = toValue(event)
        return live.value[id] ?? free_seats
    })
}

export function useEventStatus(event: MaybeRefOrGetter<Pick<EventItem, 'id' | 'status'>>) {
    const statuses = useLiveStatuses()
    return computed(() => {
        const { id, status } = toValue(event)
        return statuses.value[id] ?? status
    })
}
