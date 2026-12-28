import { useState, type FormEvent } from 'react'

import { apiStatus } from '../services/api'
import type { Credentials } from '../services/auth'

interface Props {
  login: (credentials: Credentials) => Promise<void>
  expired: boolean
}

export default function LoginPage({ login, expired }: Props) {
  const [error, setError] = useState('')
  const [pending, setPending] = useState(false)

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const form = event.currentTarget
    const data = new FormData(form)
    setError('')
    setPending(true)
    try {
      await login({ username: String(data.get('username')), password: String(data.get('password')) })
    } catch (failure: unknown) {
      const fields = form.elements
      const password = fields.namedItem('password') as HTMLInputElement
      password.value = ''
      const status = apiStatus(failure)
      if (status === 401) setError('Invalid username or password.')
      else if (status === 429) setError('Too many attempts. Try again later.')
      else if (status === 403) setError('Sign-in was denied. Reload this page and try again.')
      else setError('Unable to sign in. Try again.')
    } finally {
      setPending(false)
    }
  }

  return (
    <main>
      <h1>Sign in to Trace</h1>
      {expired && <p role="status">Your session expired. Sign in again to continue.</p>}
      <form onSubmit={submit} aria-busy={pending}>
        <div className="field">
          <label htmlFor="username">Username</label>
          <input id="username" name="username" autoComplete="username" required maxLength={50} />
        </div>
        <div className="field">
          <label htmlFor="password">Password</label>
          <input
            id="password"
            name="password"
            type="password"
            autoComplete="current-password"
            required
            maxLength={128}
          />
        </div>
        {error && <p role="alert">{error}</p>}
        <button type="submit" disabled={pending}>{pending ? 'Signing in…' : 'Sign in'}</button>
      </form>
    </main>
  )
}
