<script setup lang="ts">
import type { Club, EventPage } from '~/types/api'

const route = useRoute()
const config = useRuntimeConfig()
const slug = computed(() => String(route.params.slug))

const { data: club, error: clubError } = await useFetch<Club>(() => `/api/clubs/slug/${slug.value}`)

if (clubError.value) {
  const notFound = clubError.value.status === 404 || clubError.value.statusCode === 404
  throw createError({
    statusCode: notFound ? 404 : 502,
    statusMessage: notFound ? 'Not Found' : 'Bad Gateway',
    message: notFound ? 'Такого клуба нет' : 'Не удалось загрузить клуб',
    fatal: true,
  })
}

const { data: events, error: eventsError } = await useFetch<EventPage>('/api/events', {
  query: { club_id: club.value!.id, size: 100 },
})

if (eventsError.value) {
  throw createError({ statusCode: 502, statusMessage: 'Bad Gateway', message: 'Не удалось загрузить мероприятия', fatal: true })
}

useSeoMeta({
  title: () => club.value?.name,
  description: () => club.value?.description,
  ogTitle: () => club.value?.name,
  ogDescription: () => club.value?.description,
  ogImage: `${config.public.siteUrl}/og-default.png`,
  ogUrl: () => `${config.public.siteUrl}/clubs/${slug.value}`,
})
</script>

<template>
  <section v-if="club">
    <NuxtLink to="/" class="back">← Вся афиша</NuxtLink>
    <h1>{{ club.name }}</h1>
    <p class="club__description">{{ club.description }}</p>

    <p v-if="!events?.items.length" class="empty">У клуба пока нет мероприятий</p>
    <div v-else class="grid">
      <EventCard v-for="event in events.items" :key="event.id" :event="event" />
    </div>
  </section>
</template>
