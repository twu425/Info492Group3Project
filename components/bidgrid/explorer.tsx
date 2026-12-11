'use client'

import dynamic from 'next/dynamic'
import { CircleHelp } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Button } from '@/components/ui/button'
import {
  CONTRACTS,
  DISTRICTS,
  ITEM_FAMILIES,
  MAX_YEAR,
  MIN_YEAR,
  type District,
  type ItemFamily,
} from '@/lib/bidgrid/data'
import type { BidItem } from '@/lib/bidgrid/build-tools'
import { createDraftId, getDraft, useDrafts, type Draft } from '@/lib/bidgrid/drafts'
import { nearestCounty, type LatLng } from '@/lib/bidgrid/estimate'
import { usePersistentBoolean } from '@/lib/bidgrid/preferences'
import { AppHeader } from './app-header'
import { BuildDrawer, type BuildDrawerHandle, type MapSegment } from './build/build-drawer'
import type { DraftPin } from './contract-map'
import { DetailModal, focusedEa, type DetailView } from './detail/detail-modal'
import { DraftsMenu } from './drafts-menu'
import { FilterSidebar, type Filters } from './filter-sidebar'
import { GlobalSearch } from './global-search'

const ContractMap = dynamic(() => import('./contract-map').then((m) => m.ContractMap), {
  ssr: false,
  loading: () => (
    <div className="flex h-full items-center justify-center text-sm text-muted-foreground">Loading map…</div>
  ),
})

interface OpenDetail {
  key: number
  view: DetailView
}

const TOUR_EXAMPLE_ITEMS: BidItem[] =
  CONTRACTS.find((contract) => contract.lineItems.filter((item) => item.quantity > 0).length >= 3)
    ?.lineItems.filter((item) => item.quantity > 0)
    .slice(0, 3)
    .map((item, index) => ({
      id: `tour-item-${index + 1}`,
      itemCode: item.itemCode,
      description: item.description,
      family: item.family,
      quantity: item.quantity,
      unit: item.unit,
      quantitySource: 'similar' as const,
    })) ?? []

function createTourExampleDraft(pin: LatLng): Draft {
  const now = Date.now()
  const county = nearestCounty(pin)
  return {
    id: createDraftId(),
    name: 'Walkthrough example',
    pin,
    county: county.name,
    district: county.district,
    messages: [],
    items: TOUR_EXAMPLE_ITEMS,
    p50Total: null,
    createdAt: now,
    updatedAt: now,
  }
}

export function Explorer({ initialEa, initialDraftId = null }: { initialEa: string | null; initialDraftId?: string | null }) {
  const [filters, setFilters] = useState<Filters>({
    families: new Set<ItemFamily>(ITEM_FAMILIES),
    districts: new Set<District>(DISTRICTS),
    yearRange: [MIN_YEAR, MAX_YEAR],
  })
  const [selectedEa, setSelectedEa] = useState<string | null>(initialEa)
  const [filtersOpen, setFiltersOpen] = useState(false)
  const [detail, setDetail] = useState<OpenDetail | null>(() =>
    initialEa ? { key: 0, view: { kind: 'contract', ea: initialEa } } : null,
  )
  const [focusEa, setFocusEa] = useState<string | null>(null)
  const [pin, setPin] = useState<LatLng | null>(null)
  const [placingPin, setPlacingPin] = useState(false)
  const [candidatePin, setCandidatePin] = useState<LatLng | null>(null)
  const [drawerMounted, setDrawerMounted] = useState(false)
  const pinRef = useRef<LatLng | null>(null)
  const lastPin = useRef<LatLng | null>(null)
  const [buildSession, setBuildSession] = useState(0)
  const [hoveredEa, setHoveredEa] = useState<string | null>(null)
  const [segment, setSegment] = useState<MapSegment | null>(null)
  const [initialDraft, setInitialDraft] = useState<Draft | null>(null)
  const [activeDraftId, setActiveDraftId] = useState<string | null>(null)
  const drawerRef = useRef<BuildDrawerHandle>(null)
  const drafts = useDrafts()
  const [sidebarCollapsed, setSidebarCollapsed] = usePersistentBoolean('bidgrid:sidebar-collapsed', false)
  const [draftPinsVisible, setDraftPinsVisible] = usePersistentBoolean('bidgrid:draft-pins', true)
  const [hasSeenExploreTour, setHasSeenExploreTour] = usePersistentBoolean('bidgrid:explore-tour-seen', false)
  const tourRef = useRef<{ start: () => void } | null>(null)
  const finishCloseBuildRef = useRef<(() => void) | null>(null)
  const autoTourStarted = useRef(false)
  const [tourReady, setTourReady] = useState(false)

  useEffect(() => {
    let disposed = false
    let cancelTour: (() => void) | undefined

    import('shepherd.js')
      .then(({ default: Shepherd }) => {
        if (disposed) return

        const tour = new Shepherd.Tour({
          useModalOverlay: true,
          keyboardNavigation: false,
          defaultStepOptions: {
            cancelIcon: { enabled: true },
            classes: 'bidgrid-tour',
            scrollTo: false,
          },
        })
        const showExampleEstimate = (point: LatLng) => {
          if (TOUR_EXAMPLE_ITEMS.length === 0) {
            console.error('Unable to load the walkthrough estimate because no sample bid items are available.')
            return
          }
          setInitialDraft(createTourExampleDraft(point))
          setActiveDraftId(null)
          setBuildSession((session) => session + 1)
          window.setTimeout(() => tour.next(), 250)
        }

        tour.addStep({
          id: 'filters',
          text: 'Use the sidebar to narrow contracts by district, bid year, and item family. You can also toggle saved-draft pins to show/hide your project pins.',
          attachTo: { element: '[data-tour="filters"]', on: 'right' },
          buttons: [{ text: 'Next', action: () => tour.next() }],
        })
        tour.addStep({
          id: 'map-navigation',
          text: 'Pan the map by left-clicking and dragging. Rotate the map by right-clicking and dragging.',
          attachTo: { element: '[data-tour="map"]', on: 'left' },
          buttons: [
            { text: 'Back', action: () => tour.back() },
            { text: 'Next', action: () => tour.next() },
          ],
        })
        tour.addStep({
          id: 'map',
          text: 'Click anywhere on the map to select your project location, then click "Continue". The estimate will include example bid items and will not be saved.',
          attachTo: { element: '[data-tour="map"]', on: 'left' },
          buttons: [
            { text: 'Back', action: () => tour.back() },
            {
              text: 'Continue',
              action: () => {
                if (pinRef.current) {
                  showExampleEstimate(pinRef.current)
                  return
                }

                const canvas = document.querySelector<HTMLCanvasElement>('.maplibregl-canvas')
                if (!canvas) {
                  console.error('Unable to start the walkthrough estimate because the map is not ready.')
                  return
                }

                const bounds = canvas.getBoundingClientRect()
                canvas.dispatchEvent(
                  new MouseEvent('click', {
                    bubbles: true,
                    clientX: bounds.left + bounds.width * 0.75,
                    clientY: bounds.top + bounds.height * 0.7,
                  }),
                )
                window.setTimeout(() => {
                  if (!pinRef.current) {
                    console.error('The walkthrough cannot continue until a map pin has been created.')
                    return
                  }
                  showExampleEstimate(pinRef.current)
                }, 250)
              },
            },
          ],
        })
        tour.addStep({
          id: 'estimate-location',
          text: 'The estimate is tied to this map location. Confirm its county and district, change the pin if needed, or save your work as a draft.',
          attachTo: { element: '[data-tour="estimate-header"]', on: 'left' },
          buttons: [
            { text: 'Back', action: () => tour.back() },
            { text: 'Next', action: () => tour.next() },
          ],
        })
        tour.addStep({
          id: 'similar-projects',
          text: 'Similar projects will automatically appear here, based on distance, date, and relevance. Currently as no description is giving, it will sort by distance.',
          attachTo: { element: '[data-tour="similar-projects"]', on: 'left' },
          buttons: [
            { text: 'Back', action: () => tour.back() },
            { text: 'Next', action: () => tour.next() },
          ],
        })
        tour.addStep({
          id: 'estimate-chat',
          text: 'Describe the work here. BidGrid uses your description to find relevant bid items and build an estimate.',
          attachTo: { element: '[data-tour="estimate-chat"]', on: 'left' },
          buttons: [
            { text: 'Back', action: () => tour.back() },
            { text: 'Next', action: () => tour.next() },
          ],
        })
        tour.addStep({
          id: 'bid-items',
          text: 'Selected bid items appear in this table, where you can review quantities, prices, comparable ranges, and totals.',
          attachTo: { element: '[data-tour="bid-items"]', on: 'left' },
          buttons: [
            { text: 'Back', action: () => tour.back() },
            { text: 'Next', action: () => tour.next() },
          ],
        })
        tour.addStep({
          id: 'close-estimate',
          text: 'This example estimate is temporary and will not be saved. Close it to return to the map and continue.',
          attachTo: { element: '[data-tour="close-estimate"]', on: 'left' },
          buttons: [
            { text: 'Back', action: () => tour.back() },
            {
              text: 'Close and continue',
              action: () => {
                const closeEstimate = finishCloseBuildRef.current
                if (!closeEstimate) {
                  console.error('Unable to close the walkthrough estimate.')
                  return
                }
                closeEstimate()
                window.setTimeout(() => tour.next(), 250)
              },
            },
          ],
        })
        tour.addStep({
          id: 'search',
          text: 'Search for item families, bid items, contracts, and bidders. You can also open search with Ctrl+K or ⌘K.',
          attachTo: { element: '[data-tour="search"]', on: 'bottom' },
          buttons: [{ text: 'Next', action: () => tour.next() }],
        })
        tour.addStep({
          id: 'drafts',
          text: 'Saved estimates are available here. Open a draft to continue working on it, or manage its name and copies.',
          attachTo: { element: '[data-tour="drafts"]', on: 'bottom' },
          buttons: [
            { text: 'Back', action: () => tour.back() },
            { text: 'Done', action: () => tour.complete() },
          ],
        })

        tourRef.current = {
          start: () => {
            tour.start()
            setHasSeenExploreTour(true)
          },
        }
        cancelTour = () => tour.cancel()
        setTourReady(true)
      })
      .catch((error: unknown) => {
        console.error('Unable to load the BidGrid walkthrough.', error)
      })

    return () => {
      disposed = true
      tourRef.current = null
      cancelTour?.()
    }
  }, [])

  const startTour = () => {
    autoTourStarted.current = true
    setSidebarCollapsed(false)
    setFiltersOpen(true)
    window.setTimeout(() => tourRef.current?.start(), 250)
  }

  useEffect(() => {
    if (!tourReady || hasSeenExploreTour || autoTourStarted.current || initialEa || initialDraftId || pin) return
    autoTourStarted.current = true
    setSidebarCollapsed(false)
    setFiltersOpen(true)
    window.setTimeout(() => tourRef.current?.start(), 250)
  }, [tourReady, hasSeenExploreTour, initialEa, initialDraftId, pin, setHasSeenExploreTour, setSidebarCollapsed])

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== '[' || e.metaKey || e.ctrlKey || e.altKey || e.defaultPrevented) return
      const t = e.target as HTMLElement | null
      if (t?.closest('input, textarea, select, dialog, [contenteditable="true"]')) return
      e.preventDefault()
      setSidebarCollapsed((c) => !c)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [setSidebarCollapsed])

  const selectContract = (ea: string | null) => {
    setSelectedEa(ea)
    window.history.replaceState(null, '', ea ? `/explore?ea=${encodeURIComponent(ea)}` : '/explore')
  }

  const openDetail = (view: DetailView) => setDetail({ key: Date.now(), view })
  const openContract = (ea: string) => openDetail({ kind: 'contract', ea })

  const closeDetail = () => {
    setDetail(null)
    setFocusEa(null)
  }

  const showOnMap = (ea: string) => {
    closeDetail()
    selectContract(ea)
  }

  const cancelReplacePin = () => {
    setPlacingPin(false)
    setCandidatePin(null)
  }

  const beginReplacePin = () => {
    setCandidatePin(null)
    setPlacingPin(true)
  }

  const confirmReplacePin = () => {
    if (!candidatePin) return
    setPin(candidatePin)
    pinRef.current = candidatePin
    drawerRef.current?.notifyPinReplaced(candidatePin)
    setPlacingPin(false)
    setCandidatePin(null)
  }

  // Escape leaves placement mode.
  useEffect(() => {
    if (!placingPin) return
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== 'Escape' || e.defaultPrevented) return
      e.preventDefault()
      cancelReplacePin()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [placingPin])

  // Keep the drawer mounted through its slide-out so it can animate closed.
  useEffect(() => {
    if (pin) {
      lastPin.current = pin
      setDrawerMounted(true)
      return
    }
    if (!drawerMounted) return
    const t = setTimeout(() => setDrawerMounted(false), 220)
    return () => clearTimeout(t)
  }, [pin, drawerMounted])

  const dropPin = (point: LatLng) => {
    if (!pin) {
      setInitialDraft(null)
      setBuildSession((s) => s + 1)
      selectContract(null)
    }
    setPin(point)
    pinRef.current = point
  }

  const finishCloseBuild = () => {
    setPin(null)
    pinRef.current = null
    setHoveredEa(null)
    setSegment(null)
    setInitialDraft(null)
    setActiveDraftId(null)
    cancelReplacePin()
  }
  useEffect(() => {
    finishCloseBuildRef.current = finishCloseBuild
  }, [finishCloseBuild])

  const loadDraft = (draft: Draft) => {
    selectContract(null)
    setHoveredEa(null)
    setSegment(null)
    setInitialDraft(draft)
    setActiveDraftId(draft.id)
    setBuildSession((s) => s + 1)
    setPin(draft.pin)
    pinRef.current = draft.pin
    cancelReplacePin()
  }

  const openDraft = (id: string) => {
    const draft = getDraft(id)
    if (!draft || (pin && activeDraftId === id)) return
    if (pin && drawerRef.current) drawerRef.current.requestClose(() => loadDraft(draft))
    else loadDraft(draft)
  }

  // /explore?draft=<id> (the "Open estimate" link on /quotes) reopens that saved estimate once.
  useEffect(() => {
    if (initialDraftId && getDraft(initialDraftId)) loadDraft(getDraft(initialDraftId)!)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const draftPins: DraftPin[] = useMemo(
    () =>
      draftPinsVisible
        ? drafts
            .filter((d) => !(pin && d.id === activeDraftId))
            .map((d) => ({ id: d.id, name: d.name, lat: d.pin.lat, lng: d.pin.lng }))
        : [],
    [drafts, draftPinsVisible, pin, activeDraftId],
  )

  const visible = useMemo(
    () =>
      CONTRACTS.filter((c) => {
        const year = Number(c.bidOpenDate.slice(0, 4))
        return (
          filters.districts.has(c.district) &&
          year >= filters.yearRange[0] &&
          year <= filters.yearRange[1] &&
          c.families.some((f) => filters.families.has(f))
        )
      }),
    [filters],
  )

  // Keep the selected or modal-focused contract on the map even if the filters hide it.
  const mapContracts = useMemo(() => {
    const extra = CONTRACTS.filter(
      (c) => (c.ea === focusEa || c.ea === selectedEa) && !visible.includes(c),
    )
    return extra.length ? [...visible, ...extra] : visible
  }, [visible, focusEa, selectedEa])

  return (
    <div className="flex h-dvh flex-col overflow-hidden">
      <AppHeader
        onToggleFilters={() => setFiltersOpen((o) => !o)}
        filtersOpen={filtersOpen}
        search={<GlobalSearch onOpenView={openDetail} />}
        actions={
          <>
            <DraftsMenu drafts={drafts} activeDraftId={pin ? activeDraftId : null} onOpen={openDraft} />
            <Button
              variant="outline"
              size="sm"
              onClick={startTour}
              disabled={!tourReady || pin !== null}
              title={pin !== null ? 'Close the active estimate to start the walkthrough' : undefined}
            >
              <CircleHelp aria-hidden="true" />
              Tour
            </Button>
          </>
        }
      />
      <div className="relative min-h-0 flex-1">
        {/* The map fills the whole area at a fixed size and never resizes when panels toggle. */}
        <main className="absolute inset-0" aria-label="Contract map" data-tour="map">
          <h1 className="sr-only">BidGrid contract map</h1>
          <ContractMap
            contracts={mapContracts}
            activeFamilies={filters.families}
            selectedEa={selectedEa}
            focusEa={focusEa}
            onSelect={openContract}
            pin={pin}
            segment={segment}
            hoveredEa={hoveredEa}
            onMapClick={dropPin}
            draftPins={draftPins}
            onOpenDraft={openDraft}
            sidebarCollapsed={sidebarCollapsed}
            drawerOpen={pin !== null}
            pinLocked={pin !== null && !placingPin}
            placing={placingPin}
            candidatePin={candidatePin}
            onPlaceCandidate={setCandidatePin}
            onConfirmPin={confirmReplacePin}
            onCancelPin={cancelReplacePin}
          />
          {!pin && !selectedEa && (
            <p className="pointer-events-none absolute bottom-3 left-1/2 -translate-x-1/2 rounded-md border bg-surface/90 px-3 py-1.5 text-xs text-subtle-foreground">
              Click anywhere on the map to start an estimate
            </p>
          )}
        </main>
        <FilterSidebar
          filters={filters}
          onChange={setFilters}
          visibleCount={visible.length}
          totalCount={CONTRACTS.length}
          open={filtersOpen}
          onClose={() => setFiltersOpen(false)}
          collapsed={sidebarCollapsed}
          onToggleCollapsed={() => setSidebarCollapsed((c) => !c)}
          draftPinsVisible={draftPinsVisible}
          onToggleDraftPins={() => setDraftPinsVisible((v) => !v)}
          draftCount={drafts.length}
        />
        {drawerMounted && (
          <BuildDrawer
            key={buildSession}
            ref={drawerRef}
            chatId={initialDraft?.id ?? `build-${buildSession}`}
            open={pin !== null}
            pin={(pin ?? lastPin.current)!}
            initialDraft={initialDraft}
            placing={placingPin}
            onReplacePin={beginReplacePin}
            onActiveDraftChange={setActiveDraftId}
            onOpenContract={openContract}
            onHoverContract={setHoveredEa}
            onOpenDetail={openDetail}
            onShowSegment={setSegment}
            onClose={finishCloseBuild}
          />
        )}
      </div>
      {detail && (
        <DetailModal
          key={detail.key}
          initial={detail.view}
          onClose={closeDetail}
          onShowOnMap={showOnMap}
          onViewChange={(view) => setFocusEa(focusedEa(view))}
        />
      )}
    </div>
  )
}
