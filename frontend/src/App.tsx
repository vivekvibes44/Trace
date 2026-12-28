import { useState } from 'react'
import { Link, Navigate, Route, Routes } from 'react-router'

import RequireAuth, { SessionStatus } from './components/common/RequireAuth'
import { useAuth } from './hooks/useAuth'
import LoginPage from './pages/LoginPage'
import NotFoundPage from './pages/NotFoundPage'

function SignedIn({ username, logout }: { username: string; logout: () => Promise<void> }) {
  const [error, setError] = useState(false)
  const [pending, setPending] = useState(false)

  async function onLogout() {
    setError(false)
    setPending(true)
    try {
      await logout()
    } catch {
      setError(true)
    } finally {
      setPending(false)
    }
  }

  return (
    <main>
      <h1>Trace</h1>
      <p>Signed in as <strong>{username}</strong>.</p>
      {error && <p role="alert">Unable to sign out. Try again.</p>}
      <button onClick={onLogout} disabled={pending}>{pending ? 'Signing out…' : 'Sign out'}</button>
    </main>
  )
}

export default function App() {
  const auth = useAuth()

  return (
    <>
      <header><Link to="/">Trace</Link></header>
      <Routes>
        <Route path="/" element={
          <RequireAuth auth={auth}>
            {auth.session && <SignedIn username={auth.session.user.username} logout={auth.logout} />}
          </RequireAuth>
        } />
        <Route path="/login" element={
          auth.pending || auth.error ? <SessionStatus auth={auth} />
            : auth.session ? <Navigate to="/" replace />
              : <LoginPage login={auth.login} expired={auth.expired} />
        } />
        <Route path="*" element={<NotFoundPage />} />
      </Routes>
    </>
  )
}
