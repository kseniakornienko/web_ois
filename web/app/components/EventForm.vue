<script setup lang="ts">
import type { Club, EventItem, Room } from '~/types/api'

const props = defineProps<{ event?: EventItem }>()
const emit = defineEmits<{ saved: [event: EventItem] }>()

const { data: options } = await useFetch<{ clubs: Club[], rooms: Room[] }>('/bff/event-form')
const onlyClub = options.value?.clubs.length === 1 ? options.value.clubs[0]!.id : null

function tomskParts(iso?: string) {
  if (!iso) return { date: '', time: '' }
  const parts = Object.fromEntries(
    new Intl.DateTimeFormat('en-CA', {
      timeZone: 'Asia/Tomsk',
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      hourCycle: 'h23',
    }).formatToParts(new Date(iso)).map(part => [part.type, part.value]),
  )
  return { date: `${parts.year}-${parts.month}-${parts.day}`, time: `${parts.hour}:${parts.minute}` }
}

const starts = tomskParts(props.event?.starts_at)
const ends = tomskParts(props.event?.ends_at)
const form = reactive({
  title: props.event?.title ?? '',
  description: props.event?.description ?? '',
  club_id: props.event?.club_id ?? onlyClub as number | null,
  room_id: props.event?.room_id ?? null as number | null,
  date: starts.date,
  start: starts.time || '18:00',
  end: ends.time || '20:00',
  capacity: props.event?.capacity ?? 30,
})

const room = computed(() => options.value?.rooms.find(item => item.id === form.room_id))
const error = ref('')
const pending = ref(false)
const editing = computed(() => !!props.event)
const tomsk = (date: string, time: string) => `${date}T${time}:00+07:00`

async function submit() {
  error.value = ''
  pending.value = true
  const body: Record<string, unknown> = {
    title: form.title,
    description: form.description,
    room_id: form.room_id,
    starts_at: tomsk(form.date, form.start),
    ends_at: tomsk(form.date, form.end),
    capacity: form.capacity,
  }
  if (!editing.value) body.club_id = form.club_id

  try {
    const saved = await $fetch<EventItem>(editing.value ? `/bff/events/${props.event!.id}` : '/bff/events', {
      method: editing.value ? 'PATCH' : 'POST',
      body,
    })
    emit('saved', saved)
  }
  catch (cause) {
    error.value = apiErrorMessage(cause)
  }
  finally {
    pending.value = false
  }
}
</script>

<template>
  <form class="form form--wide" @submit.prevent="submit">
    <h1>{{ editing ? 'Изменить мероприятие' : 'Новое мероприятие' }}</h1>

    <label class="field">
      <span>Название</span>
      <input v-model.trim="form.title" required minlength="3" maxlength="200">
    </label>

    <label class="field">
      <span>Описание</span>
      <textarea v-model.trim="form.description" rows="4" maxlength="5000" />
    </label>

    <div class="form__row">
      <label class="field">
        <span>Клуб</span>
        <select v-model.number="form.club_id" required :disabled="editing">
          <option :value="null" disabled>Выберите клуб</option>
          <option v-for="club in options?.clubs" :key="club.id" :value="club.id">{{ club.name }}</option>
        </select>
      </label>
      <label class="field">
        <span>Аудитория</span>
        <select v-model.number="form.room_id" required>
          <option :value="null" disabled>Выберите аудиторию</option>
          <option v-for="item in options?.rooms" :key="item.id" :value="item.id">
            {{ item.name }} — до {{ item.capacity }} мест
          </option>
        </select>
      </label>
    </div>

    <div class="form__row">
      <label class="field">
        <span>Дата</span>
        <input v-model="form.date" type="date" required>
      </label>
      <label class="field">
        <span>Начало</span>
        <input v-model="form.start" type="time" required>
      </label>
      <label class="field">
        <span>Конец</span>
        <input v-model="form.end" type="time" required>
      </label>
      <label class="field">
        <span>Мест</span>
        <input v-model.number="form.capacity" type="number" required min="1" :max="room?.capacity ?? 1000">
      </label>
    </div>

    <p class="form__hint">
      Время — по Томску. {{ editing ? 'Клуб мероприятия изменить нельзя.' : 'После создания мероприятие уходит на модерацию.' }}
    </p>
    <p v-if="error" class="form__error" role="alert">{{ error }}</p>
    <button class="button" :disabled="pending">
      {{ pending ? (editing ? 'Сохраняем…' : 'Создаём…') : (editing ? 'Сохранить' : 'Создать') }}
    </button>
  </form>
</template>
