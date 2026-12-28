import { api, apiStatus } from './api'

export interface AuthSession {
  user: {
    id: number
    username: string
    role: 'administrator' | 'analyst'
  }
  csrf_token: string
  expires_in_seconds: number
}

export interface Credentials {
  username: string
  password: string
}

export async function getSession(signal?: AbortSignal): Promise<AuthSession | null> {
  try {
    const { data } = await api.get<AuthSession>('/auth/me', { signal })
    return data
  } catch (error: unknown) {
    if (apiStatus(error) === 401) return null
    throw error
  }
}

export async function signIn(credentials: Credentials): Promise<AuthSession> {
  const { data } = await api.post<AuthSession>('/auth/login', credentials)
  return data
}

export async function signOut(csrfToken: string): Promise<void> {
  try {
    await api.post('/auth/logout', null, { headers: { 'X-CSRF-Token': csrfToken } })
  } catch (error: unknown) {
    if (apiStatus(error) !== 401) throw error
  }
}
