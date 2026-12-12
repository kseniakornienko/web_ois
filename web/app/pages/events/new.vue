<script setup lang="ts">
import type { EventItem } from '~/types/api'

definePageMeta({ middleware: 'organizer' })
useSeoMeta({ title: 'Новое мероприятие', robots: 'noindex' })

async function saved(event: EventItem) {
  await navigateTo(`/events/${event.id}`)
}
</script>

<template>
  <EventForm @saved="saved" />
</template>
