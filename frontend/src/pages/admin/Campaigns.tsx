import { useState } from 'react'
import { EmptyState, ErrorNote, PageLoader, StatusBadge } from '../../components/ui'
import { api } from '../../lib/api'
import { formatINR } from '../../lib/format'
import type { Page } from '../../lib/types'
import { useApi } from '../../lib/useApi'

interface ReviewCampaign {
  id: string
  business_name: string
  product_name: string
  title: string
  brief: string
  objective: string
  placements: string[]
  target_city: string
  budget_paise: number
  status: string
  review_note: string
}

export default function AdminCampaigns() {
  const [status, setStatus] = useState('pending_review')
  const [busy, setBusy] = useState('')
  const [actionError, setActionError] = useState('')
  const { data, loading, error, reload } = useApi<Page<ReviewCampaign>>(`/admin/campaigns?status=${status}`, [status])

  async function review(campaign: ReviewCampaign, action: 'approve' | 'reject') {
    const note = action === 'reject' ? prompt('Rejection reason') ?? '' : 'Reviewed and approved'
    if (action === 'reject' && !note.trim()) return
    setBusy(campaign.id)
    setActionError('')
    try {
      await api.post(`/admin/campaigns/${campaign.id}/review`, { action, note })
      await reload()
    } catch (error) {
      setActionError(error instanceof Error ? error.message : 'Could not review campaign')
    } finally {
      setBusy('')
    }
  }

  return (
    <>
      <div className="page-head"><div><h1>Campaign review</h1><p>Review sponsored campaign content before it can be activated.</p></div></div>
      <div className="pill-row mb-2">{['pending_review', 'approved', 'rejected'].map((value) => <button key={value} className={`pill ${status === value ? 'active' : ''}`} onClick={() => setStatus(value)}>{value.replace('_', ' ')}</button>)}</div>
      <ErrorNote message={error || actionError} />
      {loading ? <PageLoader /> : data?.items.length ? (
        <div className="stack">{data.items.map((campaign) => (
          <div className="card" key={campaign.id}>
            <div className="row-between"><div><strong>{campaign.title}</strong><div className="small muted">{campaign.business_name} · {campaign.product_name || 'Business page'}</div></div><StatusBadge status={campaign.status} /></div>
            <p>{campaign.brief}</p>
            <div className="small muted">{campaign.objective.replaceAll('_', ' ')} · {campaign.placements.join(', ')} · {campaign.target_city || 'All cities'} · Budget {formatINR(campaign.budget_paise)}</div>
            {campaign.review_note ? <div className="small mt-1">Review note: {campaign.review_note}</div> : null}
            {campaign.status === 'pending_review' ? <div className="row mt-1">
              <button className="btn btn-primary btn-sm" disabled={busy === campaign.id} onClick={() => void review(campaign, 'approve')}>Approve</button>
              <button className="btn btn-ghost btn-sm" disabled={busy === campaign.id} onClick={() => void review(campaign, 'reject')}>Reject</button>
            </div> : null}
          </div>
        ))}</div>
      ) : <EmptyState title={`No ${status.replace('_', ' ')} campaigns`} />}
    </>
  )
}
