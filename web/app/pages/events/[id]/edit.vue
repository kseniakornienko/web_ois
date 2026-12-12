<script setup lang="ts">
import type { EventItem } from '~/types/api'

definePageMeta({ middleware: 'auth' })

const route = useRoute()
const user = useUser()
const id = String(route.params.id)

if (!/^\d+$/.test(id)) {
  throw createError({ statusCode: 404, statusMessage: 'Not Found', message: 'Такого мероприятия нет', fatal: true })
}

const { data: event, error } = await useFetch<EventItem>(`/api/events/${id}`)
if (error.value || !event.value) {
  const notFound = error.value?.status === 404 || error.value?.status === 422
  throw createError({
    statusCode: notFound ? 404 : 502,
    statusMessage: notFound ? 'Not Found' : 'Bad Gateway',
    message: notFound ? 'Такого мероприятия нет' : 'Не удалось загрузить мероприятие',
    fatal: true,
  })
}

const canManage = user.value?.role === 'admin'
  || (user.value?.role === 'organizer' && user.value.clubs.some(club => club.id === event.value!.club_id))

if (!canManage) {
  throw createError({
    statusCode: 403,
    statusMessage: 'Forbidden',
    message: 'Изменять мероприятие могут только организаторы его клуба и администратор',
    fatal: true,
  })
}

useSeoMeta({ title: `Изменить: ${event.value.title}`, robots: 'noindex' })

async function saved(updated: EventItem) {
  await navigateTo(`/events/${updated.id}`)
}
</script>

<template>
  <EventForm v-if="event" :event="event" @saved="saved" />
</template>
