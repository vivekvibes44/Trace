import type { ReactNode } from 'react'
import { Navigate } from 'react-router'

import type { useAuth } from '../../hooks/useAuth'
import { apiStatus } from '../../services/api'

type AuthState = ReturnType<typeof useAuth>

export function SessionStatus({ auth }: { auth: AuthState }) {
  if (auth.pending) {
    return <main><p role="status">Checking your session…</p></main>
  }
  return (
    <main>
      <h1>{apiStatus(auth.error) === 403 ? 'Access denied' : 'Session unavailable'}</h1>
      <button onClick={auth.retry}>Check again</button>
    </main>
  )
}

export default function RequireAuth({ auth, children }: { auth: AuthState; children: ReactNode }) {
  if (auth.pending || auth.error) return <SessionStatus auth={auth} />
  if (!auth.session) return <Navigate to="/login" replace />
  return children
}
