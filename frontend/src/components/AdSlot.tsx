import { useEffect, useRef, useState } from 'react'
import { useLocation } from 'react-router-dom'
import { resolveAdSlot } from '../lib/ads'

declare global {
  interface Window {
    adsbygoogle?: Record<string, unknown>[]
  }
}

export default function AdSlot({ placement }: { placement: 'guideMiddle' | 'guideEnd' }) {
  const { pathname } = useLocation()
  const [consentGranted, setConsentGranted] = useState(false)
  const slot = placement === 'guideMiddle'
    ? import.meta.env.VITE_ADSENSE_SLOT_GUIDE_MIDDLE
    : import.meta.env.VITE_ADSENSE_SLOT_GUIDE_END
  const resolved = resolveAdSlot({
    enabled: import.meta.env.VITE_ADSENSE_ENABLED === 'true',
    consentReady: import.meta.env.VITE_ADSENSE_CONSENT_READY === 'true',
    consentGranted,
    clientId: import.meta.env.VITE_ADSENSE_CLIENT_ID || '',
    slotId: slot || '',
    pathname,
  })
  const adRef = useRef<HTMLModElement>(null)

  useEffect(() => {
    const handleConsent = (event: Event) => {
      const detail = (event as CustomEvent<{ granted?: boolean }>).detail
      setConsentGranted(detail?.granted === true)
    }
    window.addEventListener('mw:advertising-consent', handleConsent)
    return () => window.removeEventListener('mw:advertising-consent', handleConsent)
  }, [])

  useEffect(() => {
    const ad = adRef.current
    if (!resolved || !ad || ad.dataset.requested === 'true') return

    let script = document.getElementById('mw-adsense-script') as HTMLScriptElement | null
    if (!script) {
      script = document.createElement('script')
      script.id = 'mw-adsense-script'
      script.async = true
      script.crossOrigin = 'anonymous'
      script.src = `https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=${resolved.clientId}`
      document.head.append(script)
    }

    ad.dataset.requested = 'true'
    window.adsbygoogle = window.adsbygoogle || []
    window.adsbygoogle.push({})
  }, [resolved])

  if (!resolved) return null

  return (
    <aside className="mw-ad-slot" aria-label="Advertisement">
      <span className="mw-ad-label">Advertisement</span>
      <ins
        ref={adRef}
        className="adsbygoogle"
        style={{ display: 'block' }}
        data-ad-client={resolved.clientId}
        data-ad-slot={resolved.slotId}
        data-ad-format="auto"
        data-full-width-responsive="true"
      />
    </aside>
  )
}
