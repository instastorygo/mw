import { useState } from 'react'
import { EmptyState, ErrorNote, PageLoader, StatusBadge } from '../../components/ui'
import { api } from '../../lib/api'
import type { Page } from '../../lib/types'
import { useApi } from '../../lib/useApi'

interface ReviewBrand {
  id: string
  name: string
  business_type: string
  website_url: string
  city: string
  registration_reference: string
  seller_id: string | null
  owner_email: string
  verification_status: string
  verification_note: string
  created_at: string
}

export default function AdminBrands() {
  const [status, setStatus] = useState('pending')
  const [busy, setBusy] = useState('')
  const [actionError, setActionError] = useState('')
  const { data, loading, error, reload } = useApi<Page<ReviewBrand>>(`/admin/brands?verification_status=${status}`, [status])

  async function review(brand: ReviewBrand, action: 'verify' | 'reject') {
    const note = action === 'reject' ? prompt('Reason for rejection') ?? '' : 'Business registration reviewed'
    if (action === 'reject' && !note.trim()) return
    setBusy(brand.id)
    setActionError('')
    try {
      await api.post(`/admin/brands/${brand.id}/review`, { action, note })
      await reload()
    } catch (reason) {
      setActionError(reason instanceof Error ? reason.message : 'Could not review this Brand account.')
    } finally {
      setBusy('')
    }
  }

  return (
    <>
      <div className="page-head"><div><h1>Brand verification</h1><p>Review external Brand identities before they can create or activate advertising campaigns.</p></div></div>
      <div className="pill-row mb-2">{['pending', 'verified', 'rejected'].map((value) => <button key={value} className={`pill ${status === value ? 'active' : ''}`} onClick={() => setStatus(value)}>{value}</button>)}</div>
      <ErrorNote message={error || actionError} />
      {loading ? <PageLoader /> : data?.items.length ? (
        <div className="stack">{data.items.map((brand) => (
          <div className="card" key={brand.id}>
            <div className="row-between"><div><strong>{brand.name}</strong><div className="small muted">{brand.business_type.replaceAll('_', ' ')} · {brand.city || 'Location not set'} · {brand.owner_email}</div></div><StatusBadge status={brand.verification_status} /></div>
            <div className="small mt-1">Registration reference: {brand.registration_reference || 'Not provided'}</div>
            {brand.website_url ? <a href={brand.website_url} target="_blank" rel="noreferrer" className="small">{brand.website_url}</a> : null}
            {brand.seller_id ? <div className="small muted mt-1">Connected to an existing Seller business; Seller products and store remain the source of truth.</div> : null}
            {brand.verification_note ? <div className="small mt-1">Review note: {brand.verification_note}</div> : null}
            {['pending', 'rejected'].includes(brand.verification_status) ? <div className="row mt-1">
              <button className="btn btn-primary btn-sm" disabled={busy === brand.id} onClick={() => void review(brand, 'verify')}>Verify</button>
              <button className="btn btn-ghost btn-sm" disabled={busy === brand.id} onClick={() => void review(brand, 'reject')}>Reject</button>
            </div> : null}
          </div>
        ))}</div>
      ) : <EmptyState title={`No ${status} Brand accounts`} />}
    </>
  )
}
