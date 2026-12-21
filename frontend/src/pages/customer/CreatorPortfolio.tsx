import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { EmptyState, ErrorNote, PageLoader } from '../../components/ui'
import { api } from '../../lib/api'
import type { PublicCreatorProfile } from '../../lib/types'
import { useApi } from '../../lib/useApi'

export default function CreatorPortfolio() {
  const { id = '' } = useParams()
  const portfolio = useApi<PublicCreatorProfile>(`/public/creator-profiles/${id}`, [id])
  const [following, setFollowing] = useState<boolean | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  async function toggleFollow() {
    setBusy(true)
    setError('')
    try {
      const next = !(following ?? portfolio.data?.following ?? false)
      await (next ? api.post(`/creator/profiles/${id}/follow`) : api.del(`/creator/profiles/${id}/follow`))
      setFollowing(next)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not update follow status')
    } finally {
      setBusy(false)
    }
  }
  async function blockCreator() {
    if (!confirm('Block this creator? Their content will be hidden from you and vice versa.')) return
    try {
      await api.post(`/creator/profiles/${id}/block`)
      await portfolio.reload()
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not block creator')
    }
  }
  if (portfolio.loading) return <div className="container section"><PageLoader /></div>
  const creator = portfolio.data
  return <main className="container section">
    <div className="breadcrumbs"><Link to="/creators">Explore creators</Link> / Portfolio</div>
    <ErrorNote message={error || portfolio.error} />
    {creator ? <>
      <header className="card creator-portfolio-head">
        <div className="creator-avatar creator-avatar-lg">{creator.display_name.slice(0, 1).toUpperCase()}</div>
        <div className="grow"><h1>{creator.display_name}</h1><p>{creator.category}{creator.location ? ` · ${creator.location}` : ''}</p><p>{creator.bio}</p>
          <span className="small muted">{creator.followers_count ?? 0} followers · {creator.audience_source.replaceAll('_', ' ')}</span>
        </div>
        {!creator.is_owner ? <div className="row"><button className="btn btn-primary" disabled={busy} onClick={() => void toggleFollow()}>{(following ?? creator.following) ? 'Following' : 'Follow'}</button><button className="btn btn-ghost" onClick={() => void blockCreator()}>Block</button></div> : null}
      </header>
      {creator.portfolio_url ? <p className="mt-2"><a className="btn btn-ghost" href={creator.portfolio_url} target="_blank" rel="noreferrer">Open portfolio</a></p> : null}
      <section className="mt-3"><h2>Creator portfolio</h2>
        {creator.posts?.length ? <div className="creator-portfolio-grid">{creator.posts.map((post) => <article className="creator-portfolio-item" key={post.id}>
          {post.media_content_type?.startsWith('video/') || post.content_type === 'reel' ? <video controls playsInline preload="metadata" src={post.media_url} /> : <img src={post.media_url} alt={post.caption || post.content_type} loading="lazy" />}
          <div><span className="badge">{post.content_type}</span><p>{post.caption}</p><small>{post.like_count ?? 0} likes · {post.comment_count ?? 0} comments</small></div>
        </article>)}</div> : <EmptyState title="No approved public portfolio items yet" />}
      </section>
      <section className="mt-3"><h2>Social platforms</h2><div className="row">{creator.platforms.map((platform) => <a className="card" key={platform.platform} href={platform.url} target="_blank" rel="noreferrer"><strong>{platform.platform}</strong><p>{platform.followers === null ? 'No follower count shared' : `${platform.followers.toLocaleString()} followers · self-reported`}</p></a>)}</div></section>
    </> : null}
  </main>
}
