export interface AdSlotSettings {
  enabled: boolean
  consentReady: boolean
  consentGranted: boolean
  clientId: string
  slotId: string
  pathname: string
}

export interface ResolvedAdSlot {
  clientId: string
  slotId: string
}

const editorialPaths = new Set([
  '/resources/compare-supplier-quotes',
  '/resources/catalogue-checklist',
  '/resources/creator-campaign-brief',
])

export function resolveAdSlot(settings: AdSlotSettings): ResolvedAdSlot | null {
  if (!settings.enabled || !settings.consentReady || !settings.consentGranted || !editorialPaths.has(settings.pathname)) return null
  if (!/^ca-pub-\d{10,24}$/.test(settings.clientId) || !/^\d{6,20}$/.test(settings.slotId)) return null
  return { clientId: settings.clientId, slotId: settings.slotId }
}
