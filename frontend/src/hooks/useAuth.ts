import { useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect, useState } from 'react'

import { getSession, signIn, signOut, type AuthSession, type Credentials } from '../services/auth'

const sessionKey = ['auth', 'session'] as const

export function useAuth() {
  const cache = useQueryClient()
  const [hadSession, setHadSession] = useState(false)
  const query = useQuery({
    queryKey: sessionKey,
    queryFn: ({ signal }) => getSession(signal),
    retry: false,
  })
  const session = query.data

  useEffect(() => {
    if (!session) return
    setHadSession(true)
    const timer = window.setTimeout(() => {
      if (cache.getQueryData(sessionKey) === session) {
        // Another tab may have renewed the idle deadline. The server decides.
        void cache.invalidateQueries({ queryKey: sessionKey })
      }
    }, session.expires_in_seconds * 1000)
    return () => window.clearTimeout(timer)
  }, [cache, session])

  async function login(credentials: Credentials) {
    const authenticated = await signIn(credentials)
    await cache.cancelQueries({ queryKey: sessionKey })
    cache.setQueryData(sessionKey, authenticated)
  }

  async function logout() {
    if (!session) return
    await signOut(session.csrf_token)
    await cache.cancelQueries({ queryKey: sessionKey })
    setHadSession(false)
    cache.setQueryData<AuthSession | null>(sessionKey, null)
  }

  return {
    session,
    pending: query.isPending,
    error: query.error,
    expired: hadSession && session === null,
    retry: () => void query.refetch(),
    login,
    logout,
  }
}
