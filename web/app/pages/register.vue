<script setup lang="ts">
import type { User } from '~/types/api'

const route = useRoute()
const user = useUser()

const form = reactive({ full_name: '', email: '', password: '' })
const fieldErrors = reactive({ email: '', password: '' })
const error = ref('')
const pending = ref(false)

const next = computed(() => {
  const value = String(route.query.next ?? '/')
  return value.startsWith('/') && !value.startsWith('//') && !value.startsWith('/\\') ? value : '/'
})

function applyErrors(cause: unknown) {
  const response = cause as { status?: number, statusCode?: number, data?: { detail?: unknown } }
  const detail = response.data?.detail

  if ((response.status ?? response.statusCode) === 409) {
    fieldErrors.email = 'Этот email уже зарегистрирован'
    return
  }
  if (Array.isArray(detail)) {
    for (const item of detail) {
      const issue = item as { loc?: unknown[], msg?: string }
      const field = issue.loc?.at(-1)
      if (field === 'password') fieldErrors.password = 'Пароль — не короче 15 символов'
      if (field === 'email') fieldErrors.email = 'Проверьте адрес почты'
    }
    if (fieldErrors.email || fieldErrors.password) return
  }
  error.value = typeof detail === 'string' ? detail : apiErrorMessage(cause)
}

async function submit() {
  fieldErrors.email = ''
  fieldErrors.password = ''
  error.value = ''
  pending.value = true
  try {
    user.value = await $fetch<User>('/bff/register', { method: 'POST', body: form })
    await navigateTo(next.value)
  }
  catch (cause) {
    applyErrors(cause)
  }
  finally {
    pending.value = false
  }
}

useSeoMeta({ title: 'Регистрация', robots: 'noindex' })
</script>

<template>
  <form class="form" @submit.prevent="submit">
    <h1>Регистрация</h1>

    <label class="field">
      <span>Имя</span>
      <input v-model.trim="form.full_name" autocomplete="name" required minlength="2" maxlength="200">
    </label>

    <label class="field">
      <span>Email</span>
      <input v-model.trim="form.email" type="email" autocomplete="username" required aria-describedby="email-error">
      <span v-if="fieldErrors.email" id="email-error" class="field__error" role="alert">{{ fieldErrors.email }}</span>
    </label>

    <label class="field">
      <span>Пароль</span>
      <input
        v-model="form.password"
        type="password"
        autocomplete="new-password"
        required
        minlength="15"
        maxlength="128"
        aria-describedby="password-hint password-error"
      >
      <span id="password-hint" class="field__hint">Не короче 15 символов</span>
      <span v-if="fieldErrors.password" id="password-error" class="field__error" role="alert">{{ fieldErrors.password }}</span>
    </label>

    <p v-if="error" class="form__error" role="alert">{{ error }}</p>
    <button class="button" :disabled="pending">{{ pending ? 'Регистрируем…' : 'Зарегистрироваться' }}</button>
    <p class="form__hint">Уже есть аккаунт? <NuxtLink :to="{ path: '/login', query: { next } }">Войти</NuxtLink></p>
  </form>
</template>
