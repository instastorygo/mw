import { useState } from 'react'
import { Link } from 'react-router-dom'
import { EmptyState, ErrorNote, PageLoader, StatusBadge } from '../../components/ui'
import { api } from '../../lib/api'
import type { CreatorComment, CreatorProfile, CreatorSocialAccount, CreatorSocialPost } from '../../lib/types'
import { useApi } from '../../lib/useApi'

type FeedFilter = 'all' | 'reel' | 'story'

function Media({ post }: { post: CreatorSocialPost }) {
  const video = post.content_type === 'reel' || post.media_content_type?.startsWith('video/')
  return (
    <div className={`creator-media creator-media-${post.content_type}`}>
      {video
        ? <video controls playsInline preload="metadata" src={post.media_url}>Video playback is not supported.</video>
        : <img src={post.media_url} alt={post.caption || `${post.content_type} by ${post.creator_name}`} loading="lazy" />}
    </div>
  )
}

function FeedCard({ post, owner }: { post: CreatorSocialPost; owner: boolean }) {
  const [comments, setComments] = useState<CreatorComment[] | null>(null)
  const [comment, setComment] = useState('')
  const [error, setError] = useState('')
  const [liked, setLiked] = useState(Boolean(post.liked))
  const [count, setCount] = useState(post.like_count ?? 0)
  const [busy, setBusy] = useState(false)
  const [notice, setNotice] = useState('')

  async function toggleLike() {
    setBusy(true)
    setError('')
    setNotice('')
    try {
      const result = liked
        ? await api.del<{ liked: boolean; like_count: number }>(`/creator/posts/${post.id}/like`)
        : await api.post<{ liked: boolean; like_count: number }>(`/creator/posts/${post.id}/like`)
      setLiked(result.liked)
      setCount(result.like_count)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not update like')
    } finally {
      setBusy(false)
    }
  }

  async function loadComments() {
    setError('')
    setNotice('')
    try {
      setComments(await api.get<CreatorComment[]>(`/creator/posts/${post.id}/comments`))
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not load comments')
    }
  }

  async function submitComment(event: React.FormEvent) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setNotice('')
    try {
      await api.post(`/creator/posts/${post.id}/comments`, { body: comment })
      setComment('')
      setNotice('Comment submitted for moderation.')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not submit comment')
    } finally {
      setBusy(false)
    }
  }

  async function report() {
    const details = prompt('Tell us why this content should be reviewed')
    if (!details?.trim()) return
    setError('')
    setNotice('')
    try {
      await api.post(`/creator/posts/${post.id}/report`, { reason: 'other', details })
      setNotice('Report submitted for review.')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not report content')
    }
  }

  return (
    <article className="creator-post-card">
      <div className="creator-post-heading">
        <Link className="creator-avatar" to={`/creators/${post.creator_id}`}>{post.creator_name.slice(0, 1).toUpperCase()}</Link>
        <div className="grow">
          <Link className="creator-name" to={`/creators/${post.creator_id}`}>{post.creator_name}</Link>
          <div className="small muted">{post.category} · {new Date(post.created_at).toLocaleDateString()}</div>
        </div>
        <StatusBadge status={post.content_type} />
      </div>
      <Media post={post} />
      <div className="creator-post-body">
        <p>{post.caption || 'Shared creator content'}</p>
        {post.expires_at ? <p className="small muted">Story expires {new Date(post.expires_at).toLocaleString()}</p> : null}
        {owner && post.status !== 'approved' ? <p className="small muted">Only you can see this while it is {post.status.replaceAll('_', ' ')}.</p> : null}
        <div className="creator-post-actions">
          {!owner ? <button className="btn btn-ghost btn-sm" disabled={busy} onClick={() => void toggleLike()}>{liked ? '♥ Liked' : '♡ Like'} · {count}</button> : <span className="small muted">{count} likes</span>}
          <button className="btn btn-ghost btn-sm" onClick={() => comments ? setComments(null) : void loadComments()}>Comments · {post.comment_count ?? 0}</button>
          {!owner ? <button className="btn btn-ghost btn-sm" onClick={() => void report()}>Report</button> : null}
        </div>
        <ErrorNote message={error} />
        {notice ? <div className="alert alert-info">{notice}</div> : null}
        {comments ? (
          <div className="creator-comments">
            {comments.map((item) => <p className="small" key={item.id}><strong>{item.display_name}</strong> {item.body}</p>)}
            {!comments.length ? <p className="small muted">No approved comments yet.</p> : null}
            {!owner ? <form className="row" onSubmit={(event) => void submitComment(event)}>
              <input aria-label="Write a comment" maxLength={1000} value={comment} onChange={(event) => setComment(event.target.value)} placeholder="Write a comment" required />
              <button className="btn btn-primary btn-sm" disabled={busy}>Comment</button>
            </form> : null}
            <p className="small muted">New comments are reviewed before appearing publicly.</p>
          </div>
        ) : null}
      </div>
    </article>
  )
}

export default function CreatorSocialPlatform() {
  const profile = useApi<CreatorProfile | null>('/creator/profile')
  const mine = useApi<CreatorSocialPost[]>(profile.data?.id ? '/creator/posts' : null, [profile.data?.id])
  const accounts = useApi<CreatorSocialAccount[]>(profile.data?.id ? '/creator/social/accounts' : null, [profile.data?.id])
  const blocks = useApi<{ user_id: string; name: string }[]>(profile.data?.id ? '/creator/blocks' : null, [profile.data?.id])
  const [filter, setFilter] = useState<FeedFilter>('all')
  const feedPath = `/public/creator-posts${filter === 'all' ? '' : `?content_type=${filter}`}`
  const feed = useApi<CreatorSocialPost[]>(feedPath, [feedPath])
  const [contentType, setContentType] = useState('post')
  const [visibility, setVisibility] = useState('public')
  const [caption, setCaption] = useState('')
  const [file, setFile] = useState<File | null>(null)
  const [busy, setBusy] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  async function upload(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (!file) return
    const formElement = event.currentTarget
    setBusy('upload')
    setError('')
    setMessage('')
    try {
      const form = new FormData()
      form.set('content_type', contentType)
      form.set('visibility', visibility)
      form.set('caption', caption)
      form.set('file', file)
      await api.upload('/creator/posts/upload', form)
      setCaption('')
      setFile(null)
      formElement.reset()
      setMessage('Your media is uploaded privately and is pending moderation.')
      await mine.reload()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Upload failed')
    } finally {
      setBusy('')
    }
  }

  async function connectInstagram() {
    setBusy('connect')
    setError('')
    try {
      const result = await api.post<{ authorization_url: string }>('/creator/social/instagram/start')
      window.location.assign(result.authorization_url)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Instagram connection is not configured')
      setBusy('')
    }
  }

  async function accountAction(account: CreatorSocialAccount, action: 'refresh' | 'disconnect') {
    setBusy(account.id)
    setError('')
    try {
      if (action === 'refresh') await api.post(`/creator/social/accounts/${account.id}/refresh`)
      else await api.del(`/creator/social/accounts/${account.id}`)
      await accounts.reload()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not update social account')
    } finally {
      setBusy('')
    }
  }

  async function unblock(userId: string) {
    setBusy(userId)
    setError('')
    try {
      await api.del(`/creator/blocks/${userId}`)
      await blocks.reload()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not unblock user')
    } finally {
      setBusy('')
    }
  }

  async function archive(post: CreatorSocialPost) {
    setBusy(post.id)
    setError('')
    try {
      await api.del(`/creator/posts/${post.id}`)
      await mine.reload()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not archive content')
    } finally {
      setBusy('')
    }
  }

  const publicPosts = feed.data ?? []
  const ownVisible = mine.data?.filter((item) => filter === 'all' || item.content_type === filter) ?? []
  const posts = [...ownVisible, ...publicPosts.filter((post) => !ownVisible.some((item) => item.id === post.id))]

  return (
    <div className="creator-platform">
      <header className="creator-platform-head">
        <div><span className="eyebrow">Creator community</span><h1>Your creative space</h1><p>Share work, discover creators and build trusted collaborations.</p></div>
        <nav className="creator-platform-nav" aria-label="Creator platform">
          <a href="#creator-feed">Home feed</a><a href="#creator-reels">Reels</a><a href="#creator-stories">Stories</a><Link to="/creators">Explore</Link>
          <Link to="/creator/collaborations">Collaborations</Link>
        </nav>
      </header>
      <ErrorNote message={error || profile.error || feed.error || mine.error || accounts.error || blocks.error} />
      {message ? <div className="alert alert-info mb-2">{message}</div> : null}
      {!profile.data && !profile.loading ? <section className="card mb-2">
        <h2>Start your creator profile</h2><p>Create your profile and portfolio to join the creator community.</p>
        <Link className="btn btn-primary" to="/creator/collaborations">Set up profile</Link>
      </section> : null}
      {profile.data ? <div className="creator-platform-grid">
        <aside className="creator-platform-aside">
          <section className="card creator-profile-summary">
            <div className="creator-avatar creator-avatar-lg">{profile.data.display_name.slice(0, 1).toUpperCase()}</div>
            <h2>{profile.data.display_name}</h2><p className="small muted">{profile.data.category}{profile.data.location ? ` · ${profile.data.location}` : ''}</p>
            <p>{profile.data.bio || 'Tell the community about your creative work.'}</p>
            <Link className="btn btn-ghost btn-sm" to="/creator/collaborations">Edit profile & portfolio</Link>
            <Link className="small mt-1" to={`/creators/${profile.data.id}`}>View public portfolio</Link>
          </section>
          <section className="card">
            <div className="row-between"><h3>Social accounts</h3><span className="badge badge-gray">{accounts.data?.filter((item) => item.status === 'connected').length ?? 0} connected</span></div>
            <p className="small muted">Official account connections only. Self-reported profile links do not count as connected accounts.</p>
            {accounts.data?.map((account) => <div className="creator-account" key={account.id}>
              <strong>{account.provider} · @{account.username || 'account'}</strong>
              <StatusBadge status={account.status} />
              <div className="row mt-1"><button className="btn btn-ghost btn-sm" disabled={busy === account.id} onClick={() => void accountAction(account, 'refresh')}>Refresh</button><button className="btn btn-ghost btn-sm" disabled={busy === account.id} onClick={() => void accountAction(account, 'disconnect')}>Disconnect</button></div>
            </div>)}
            <button className="btn btn-primary btn-sm mt-1" disabled={busy === 'connect'} onClick={() => void connectInstagram()}>Connect Instagram</button>
            <p className="small muted mt-1">Connection requires configured Meta credentials and approved permissions. No metrics are fabricated.</p>
            {blocks.data?.length ? <div className="creator-account"><h3>Blocked users</h3>{blocks.data.map((blocked) => <div className="row-between mt-1" key={blocked.user_id}><span>{blocked.name}</span><button className="btn btn-ghost btn-sm" disabled={busy === blocked.user_id} onClick={() => void unblock(blocked.user_id)}>Unblock</button></div>)}</div> : null}
          </section>
        </aside>

        <main className="creator-platform-main">
          <section className="card mb-2">
            <h2>Share a post, Reel or Story</h2>
            <p className="small muted">Uploads are private until approved. A Story's 24-hour public window starts after approval. Only JPEG, PNG, WebP, MP4 and WebM files are supported.</p>
            <form className="creator-upload-form" onSubmit={(event) => void upload(event)}>
              <label className="field">Format<select value={contentType} onChange={(event) => setContentType(event.target.value)}><option value="post">Post</option><option value="reel">Reel</option><option value="story">Story</option></select></label>
              <label className="field">Audience<select value={visibility} onChange={(event) => setVisibility(event.target.value)}><option value="public">Public</option><option value="followers">Followers</option><option value="private">Only me</option></select></label>
              <label className="field creator-upload-file">Choose photo or video<input required type="file" accept="image/jpeg,image/png,image/webp,video/mp4,video/webm" onChange={(event) => setFile(event.target.files?.[0] ?? null)} /></label>
              <label className="field creator-upload-caption">Caption<textarea maxLength={3000} value={caption} onChange={(event) => setCaption(event.target.value)} /></label>
              <button className="btn btn-primary" disabled={busy === 'upload' || !file}>{busy === 'upload' ? 'Uploading…' : 'Upload for review'}</button>
            </form>
          </section>
          <section id="creator-feed" className="creator-feed">
            <div className="row-between"><div><h2>Community feed</h2><p className="small muted">Approved content from creators who chose to be discoverable.</p></div>
              <div className="pill-row">{(['all', 'reel', 'story'] as const).map((value) => <button key={value} className={`pill ${filter === value ? 'active' : ''}`} onClick={() => setFilter(value)}>{value === 'all' ? 'All posts' : value === 'reel' ? 'Reels' : 'Stories'}</button>)}</div>
            </div>
            {feed.loading || mine.loading ? <PageLoader /> : posts.length ? <div className="creator-feed-list">{posts.map((post) => <div key={post.id}>
              <FeedCard post={post} owner={ownVisible.some((item) => item.id === post.id)} />
              {ownVisible.some((item) => item.id === post.id) ? <button className="btn btn-ghost btn-sm mt-1" disabled={busy === post.id} onClick={() => void archive(post)}>Archive my submission</button> : null}
            </div>)}</div> : <EmptyState title="No creator posts to show yet" />}
          </section>
          <section id="creator-reels" className="creator-section-anchor"><h2>Reels</h2><p className="small muted">Short-form videos from the creator community.</p></section>
          <section id="creator-stories" className="creator-section-anchor"><h2>Stories</h2><p className="small muted">Approved Stories stay available for 24 hours, then expire.</p></section>
          {mine.data?.some((post) => post.status === 'rejected') ? <section className="card mt-2"><h2>Moderation appeals</h2>
            {mine.data.filter((post) => post.status === 'rejected').map((post) => <Appeal key={post.id} post={post} onComplete={() => void mine.reload()} />)}
          </section> : null}
        </main>
      </div> : null}
    </div>
  )
}

function Appeal({ post, onComplete }: { post: CreatorSocialPost; onComplete: () => void }) {
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [sent, setSent] = useState(false)
  async function submit(event: React.FormEvent) {
    event.preventDefault()
    setError('')
    try {
      await api.post(`/creator/posts/${post.id}/appeals`, { message })
      setSent(true)
      onComplete()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not submit appeal')
    }
  }
  return <form className="card mt-1" onSubmit={(event) => void submit(event)}>
    <strong>{post.content_type} · {post.moderation_note || 'Rejected'}</strong>
    {sent ? <p className="small">Appeal submitted.</p> : <><label className="field">Appeal message<textarea minLength={20} maxLength={2000} required value={message} onChange={(event) => setMessage(event.target.value)} /></label><ErrorNote message={error} /><button className="btn btn-ghost btn-sm">Submit appeal</button></>}
  </form>
}
