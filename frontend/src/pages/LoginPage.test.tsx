import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { AxiosError } from 'axios'
import { MemoryRouter } from 'react-router'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import App from '../App'
import { api } from '../services/api'

const get = vi.spyOn(api, 'get')
const post = vi.spyOn(api, 'post')
const username = 'trace-admin'
const password = 'synthetic-test-password'

function session() {
  return {
    user: { id: 1, username, role: 'administrator' },
    csrf_token: 'fixture-csrf-value',
    expires_in_seconds: 30,
  }
}

function httpError(status: number) {
  return Object.assign(new AxiosError(), { response: { status } })
}

function renderTrace(route = '/') {
  const client = new QueryClient()
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[route]}>
        <App />
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return client
}

async function fillAndSubmit() {
  const user = userEvent.setup()
  await user.type(screen.getByLabelText('Username'), username)
  await user.type(screen.getByLabelText('Password'), password)
  await user.click(screen.getByRole('button', { name: 'Sign in' }))
}

beforeEach(() => {
  get.mockReset().mockRejectedValue(httpError(401))
  post.mockReset()
})

afterEach(() => {
  vi.useRealTimers()
})

describe('Trace login', () => {
  it('guards the root route, signs in and redirects into the shell', async () => {
    post.mockResolvedValue({ data: session() })
    renderTrace()
    expect(await screen.findByRole('heading', { name: 'Sign in to Trace' })).toBeVisible()
    await fillAndSubmit()
    expect(await screen.findByText(username)).toBeVisible()
    expect(post).toHaveBeenCalledWith('/auth/login', { username, password })
  })

  it.each([
    [401, 'Invalid username or password.'],
    [403, 'Sign-in was denied. Reload this page and try again.'],
    [429, 'Too many attempts. Try again later.'],
  ])('announces status %s to the user and clears the failed password', async (status, message) => {
    post.mockRejectedValue(httpError(status))
    renderTrace('/login')
    await screen.findByRole('heading', { name: 'Sign in to Trace' })
    await fillAndSubmit()
    expect(await screen.findByRole('alert')).toHaveTextContent(message)
    expect(screen.getByLabelText('Password')).toHaveValue('')
  })

  it('shows a denied session check and protects the shell', async () => {
    get.mockRejectedValue(httpError(403))
    renderTrace()
    expect(await screen.findByRole('heading', { name: 'Access denied' })).toBeVisible()
    expect(screen.queryByRole('button', { name: 'Sign out' })).not.toBeInTheDocument()
  })

  it('reacts when the server rejects an expired session', async () => {
    get.mockResolvedValueOnce({ data: session() })
    const client = renderTrace()
    expect(await screen.findByText(username)).toBeVisible()
    await act(async () => {
      await client.invalidateQueries({ queryKey: ['auth', 'session'] })
    })
    expect(await screen.findByRole('heading', { name: 'Sign in to Trace' })).toBeVisible()
    expect(screen.getByRole('status')).toHaveTextContent('Your session expired.')
  })

  it('returns to sign-in when the current session reaches its deadline', async () => {
    vi.useFakeTimers()
    const authenticated = session()
    get.mockResolvedValueOnce({ data: authenticated })
    renderTrace()
    await act(async () => { await vi.advanceTimersByTimeAsync(1) })
    await act(async () => { await vi.advanceTimersByTimeAsync(1) })
    expect(screen.getByText(username)).toBeVisible()
    await act(async () => { await vi.advanceTimersByTimeAsync(30_000) })
    await act(async () => { await vi.advanceTimersByTimeAsync(1) })
    expect(screen.getByRole('heading', { name: 'Sign in to Trace' })).toBeVisible()
    expect(screen.getByRole('status')).toHaveTextContent('Your session expired.')
  })

  it('restores a session and signs out with its CSRF token', async () => {
    get.mockResolvedValueOnce({ data: session() })
    post.mockResolvedValue({ status: 204 })
    const user = userEvent.setup()
    renderTrace('/login')
    await user.click(await screen.findByRole('button', { name: 'Sign out' }))
    expect(await screen.findByRole('heading', { name: 'Sign in to Trace' })).toBeVisible()
    expect(post).toHaveBeenCalledWith('/auth/logout', null, {
      headers: { 'X-CSRF-Token': 'fixture-csrf-value' },
    })
    expect(screen.queryByRole('status')).not.toBeInTheDocument()
  })
})
