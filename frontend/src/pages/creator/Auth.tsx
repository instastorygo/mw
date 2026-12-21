import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { ErrorNote } from '../../components/ui'
import { useAuth } from '../../lib/auth'

export default function CreatorAuth({ initialMode = 'login' }: { initialMode?: 'login' | 'register' }) {
  const { user, login, register, logout } = useAuth()
  const navigate = useNavigate()
  const [params] = useSearchParams()
  const [mode, setMode] = useState(initialMode)
  const [form, setForm] = useState({ name: '', email: '', password: '' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event: React.FormEvent) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      if (mode === 'login') {
        await login(form.email, form.password)
      } else {
        await register({
          email: form.email,
          password: form.password,
          name: form.name,
          role: 'customer',
        })
      }
      const requested = params.get('next') || ''
      navigate(requested.startsWith('/') && !requested.startsWith('//') ? requested : '/creator', { replace: true })
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not complete Creator Platform sign in.')
    } finally {
      setBusy(false)
    }
  }

  if (user) {
    return (
      <div className="container section" style={{ maxWidth: 680 }}>
        <div className="card card-lg">
          <div className="eyebrow">MinuteWay Creator Platform</div>
          <h1>You are signed in</h1>
          <p className="muted">Use your existing MinuteWay identity to open or create your Creator profile.</p>
          <div className="row">
            <Link className="btn btn-primary" to="/creator">Open Creator workspace</Link>
            <button className="btn btn-ghost" onClick={() => void logout()}>Sign out</button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="container section" style={{ maxWidth: 900 }}>
      <div className="split">
        <div className="card card-lg">
          <div className="eyebrow">MinuteWay Creator Platform</div>
          <h1>{mode === 'login' ? 'Creator sign in' : 'Join as a creator'}</h1>
          <p className="muted">A dedicated creator workspace using the same MinuteWay identity system.</p>
          <form className="stack" onSubmit={(event) => void submit(event)}>
            {mode === 'register' ? (
              <label className="field">Your name
                <input required minLength={2} maxLength={120} value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} />
              </label>
            ) : null}
            <label className="field">Email
              <input required type="email" value={form.email} onChange={(event) => setForm({ ...form, email: event.target.value })} />
            </label>
            <label className="field">Password
              <input required type="password" minLength={mode === 'register' ? 8 : undefined} value={form.password} onChange={(event) => setForm({ ...form, password: event.target.value })} />
            </label>
            <ErrorNote message={error} />
            <button className="btn btn-primary btn-block" disabled={busy}>
              {busy ? 'Please wait…' : mode === 'login' ? 'Sign in to Creator Platform' : 'Create Creator account'}
            </button>
            <div className="small muted center">
              {mode === 'login' ? <>New creator? <button type="button" className="link" onClick={() => setMode('register')}>Create an account</button></> : <>Already have an account? <button type="button" className="link" onClick={() => setMode('login')}>Sign in</button></>}
            </div>
          </form>
        </div>
        <div className="card card-dark card-lg">
          <h2 style={{ color: 'white' }}>Create with a clear record of what is real.</h2>
          <div className="stack mt-2">
            <p className="small" style={{ color: '#cbd5e1' }}>Build a profile, add portfolio links, submit posts, Reels and Stories for review, and manage brand collaborations.</p>
            <p className="small" style={{ color: '#cbd5e1' }}>Follower information remains self-reported unless a supported official connection verifies it. No Instagram account is connected unless OAuth is actually completed.</p>
            <Link className="btn btn-ghost" to="/auth">MinuteWay account sign in</Link>
          </div>
        </div>
      </div>
    </div>
  )
}
