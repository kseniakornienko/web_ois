type ApiParticipant = {
  user_id: number
  full_name: string
  email: string
  created_at: string
}

export default defineEventHandler(async (event) => {
  const id = idParam(event)
  const answer = await callApi<ApiParticipant[]>(event, `/api/events/${id}/registrations`)
  setResponseStatus(event, answer.status)

  if (answer.status !== 200 || !Array.isArray(answer.data)) {
    return answer.data
  }

  return answer.data.map(({ user_id, full_name, created_at }) => ({
    user_id,
    full_name,
    created_at,
  }))
})
