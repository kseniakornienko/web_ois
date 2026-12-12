type RegisterBody = {
  full_name: string
  email: string
  password: string
}

export default defineEventHandler(async (event) => {
  const body = await readBody<RegisterBody>(event)
  const registered = await callApi(event, '/api/auth/register', { method: 'POST', body })

  if (registered.status !== 201) {
    setResponseStatus(event, registered.status)
    return registered.data
  }

  try {
    const loggedIn = await callApi(event, '/api/auth/login', {
      method: 'POST',
      body: { email: body.email, password: body.password },
    })
    if (loggedIn.status === 201) {
      setResponseStatus(event, loggedIn.status)
      return loggedIn.data
    }
  }
  catch {
    // Пользователь уже создан, поэтому повторная регистрация только даст 409.
  }

  setResponseStatus(event, 503)
  return {
    detail: 'Аккаунт создан, но автоматически войти не удалось. Войдите с указанными email и паролем.',
  }
})
