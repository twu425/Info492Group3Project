import Link from 'next/link'
import { buttonVariants } from '@/components/ui/button'
import { cn } from '@/lib/utils'

// All page wording and figures live here. Edit this object to change the text.
const copy = {
  brand: 'BidGrid',
  loginLabel: 'Log in',
  loginHref: '/login',
  newToBidGrid: 'New to BidGrid? Login to jump into an interactive tutorial or',
  walkthroughLabel: 'Watch the walkthrough',
  walkthroughHref: '/walkthrough',

  hero: {
    eyebrow: 'For civil estimators and subcontractors',
    headline: 'Catch Up to 66% of Problematic Bid Descriptions That Result in Pre-Bid RFIs',
    subhead:
      'Describe your project and an agent finds comparable past Caltrans bid items nearby, then turns them into a bid item list you can check, edit, and receive feedback on from subcontractors.',
  },
  //We claim that an agent-assisted tool that retrieves comparable past bid items, adjusts them for location and site conditions, and presents them as editable price ranges, can measurably reduce estimate error on public heavy civil projects.
  thesis: {
    eyebrow: "What is BidGrid?",
    quote:
      'BidGrid is an all-in-one tool to help civil Caltrans estimators through every step of the pricing process. ',
  },

  howItWorks: {
    eyebrow: 'How it works',
    steps: [
      {
        title: 'Describe the work',
        body: 'Drop a pin on the map and tell the agent what the project involves.',
      },
      {
        title: 'Get comparable items',
        body: 'The agent finds comparable past bid items from within 50 miles of your project.',
      },
      {
        title: 'Request quotes from subs',
        body: 'Where past bids are thin, send items to a subcontractor. The agent drafts the request and brings their prices back, checked against past bids.',
      },
      {
        title: 'Make the estimate yours',
        body: 'Use or decline each quoted price, edit quantities and unit prices against the P25–P75 market range, then export to CSV.',
      },
    ],
  },
  relevantBids: {
    headline: 'Easily find relevant bids based on multiple parameters',
    blurb:
      'Example results for a query of half a mile of concrete sidewalks. The AI agent automatically attempts to find the closest match in the line item to previous bids, based on distance, date, and quantity.',
    cards: [
      { ea: '10-1140504', match: '67%', date: '2026-02-25', distance: '13 mi', title: 'Asphalt, Traffic Control, ...', lowBid: '$837.5K' },
      { ea: '09-374304', match: '66%', date: '2026-05-14', distance: '38 mi', title: 'Hot Mix Asphalt, Other, Reinforc...', lowBid: '$5.7M' },
      { ea: '10-1K6204', match: '59%', date: '2026-07-16', distance: '69 mi', title: 'Hot Mix Asphalt, Minor Concrete,...', lowBid: '$1M' },
      { ea: '10-1T3004', match: '57%', date: '2026-03-18', distance: '34 mi', title: 'Bridge Deck & Rehab, Sign...', lowBid: '$1.1M' },
      { ea: '11-2B1804', match: '54%', date: '2026-08-06', distance: '81 mi', title: 'Drainage, Earthwork, Structures...', lowBid: '$3.2M' },
      { ea: '07-312804', match: '51%', date: '2026-09-21', distance: '92 mi', title: 'Roadway Excavation, Paving...', lowBid: '$8.4M' },
    ],
  },
  performance: {
    headline: 'More effective than a keyword search*',
    subhead:
      'Our estimation agent identifies more relevant work types, more accurate work types, and delivers more reliable pricing than manual searching alone.',
    sampleNote: '*Based on a sample of 15 real Caltrans bids, with estimates and scopes compared against the final bid result.',
    metrics: [
      { before: '88%', after: '98%', label: 'Scope accuracy', detail: 'Of the work types identified, 98% were correct' },
      { before: '57%', after: '73%', label: 'Scope coverage', detail: 'Percentage of work types identified of total relevant work types' },
      { before: '140%', after: '48%', label: 'Total estimate error', detail: 'Average cumulative error across the entire project' },
      { before: '61.5%', after: '46.5%', label: 'Item price error', detail: 'Average price error per item' },
    ],
  },

  data: {
    eyebrow: 'Built on real Caltrans bids',
    figures: [
      { value: '239', label: 'contracts' },
      { value: '73,832', label: 'line-item bid rows' },
      { value: '12', label: 'Caltrans districts' },
      { value: 'Jan–Sep 2026', label: 'bid dates' },
    ],
  },

  closing: {
    headline: 'Start your next estimate from real bids.',
  },
}

function LoginButton({ className }: { className?: string }) {
  return (
    <Link href={copy.loginHref} className={cn(buttonVariants({ size: 'lg' }), 'px-4', className)}>
      {copy.loginLabel}
    </Link>
  )
}

function WalkthroughLink({ className }: { className?: string }) {
  return (
    <p className={cn('text-sm text-subtle-foreground', className)}>
      {copy.newToBidGrid}{' '}
      <Link href={copy.walkthroughHref} className="rounded-sm font-medium text-foreground underline-offset-4 hover:underline">
        {copy.walkthroughLabel} →
      </Link>
    </p>
  )
}

export function LandingPage() {
  return (
    <div>
      {/* Header: line runs edge to edge, content sits in the same centred column as the page */}
      <header className="border-b">
        <div className="mx-auto flex h-14 max-w-6xl items-center px-4 sm:px-6">
          <span className="flex items-center gap-3">
            <span aria-hidden="true" className="grid size-6 grid-cols-2 gap-0.5 rounded-md bg-surface p-1 ring-1 ring-border">
              <span className="rounded-[1px] bg-primary" />
              <span className="rounded-[1px] bg-subtle-foreground/40" />
              <span className="rounded-[1px] bg-subtle-foreground/40" />
              <span className="rounded-[1px] bg-subtle-foreground/40" />
            </span>
            <span className="text-[15px] font-semibold tracking-tight">{copy.brand}</span>
          </span>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 text-center sm:px-6">
        {/* Hero: value proposition */}
        <section
          className="relative mx-[-1rem] overflow-hidden border-b py-16 sm:mx-[-1.5rem] sm:py-24 lg:mx-[-2.5rem]"
          style={{
            backgroundImage:
              "linear-gradient(rgba(11, 11, 12, 0.78), rgba(11, 11, 12, 0.88)), url('/landing-hero.png')",
            backgroundSize: 'cover',
            backgroundPosition: 'center',
          }}
        >
          <div className="relative z-10 px-4 sm:px-6">
            <p className="eyebrow text-[#d1d5db]">{copy.hero.eyebrow}</p>
            <h1 className="mx-auto mt-4 max-w-4xl text-4xl font-semibold tracking-tight text-balance text-white sm:text-5xl">
              {copy.hero.headline}
            </h1>
            <p className="mx-auto mt-6 max-w-3xl text-xl text-white/80 sm:text-2xl">{copy.hero.subhead}</p>
            <LoginButton className="mt-8" />
            <WalkthroughLink className="mt-4 text-white [&>a]:text-white [&>a]:font-semibold" />
          </div>
        </section>

        {/* Thesis */}
        {/* <section className="border-t py-12">
          <h2 className="eyebrow">{copy.thesis.eyebrow}</h2>
          <blockquote className="mx-auto mt-4 max-w-4xl text-lg sm:text-xl">
            {copy.thesis.quote}
          </blockquote>
        </section> */}



        {/* How it works */}
        <section className="border-t py-12">
          <h2 className="text-2xl font-bold text-foreground sm:text-3xl">
            {copy.howItWorks.eyebrow}
          </h2>
          <ol className="mt-6 grid gap-8 sm:grid-cols-2 lg:grid-cols-4">
            {copy.howItWorks.steps.map((step, index) => (
              <li key={step.title}>
                <p className="font-mono text-2xl font-bold text-primary sm:text-3xl">{index + 1}</p>
                <h3 className="mt-2 text-base font-medium sm:text-lg">{step.title}</h3>
                <p className="mt-2 text-base leading-relaxed text-subtle-foreground">{step.body}</p>
              </li>
            ))}
          </ol>
        </section>

        {/* Relevant bids */}
        <section className="mx-[-1rem] border-t py-12 pb-16 text-left sm:mx-[-1.5rem] lg:mx-[-2.5rem]">
          <h2 className="px-4 text-center text-2xl font-semibold tracking-tight sm:px-6 sm:text-3xl">
            {copy.relevantBids.headline}
          </h2>
          <p className="mx-auto mt-3 max-w-3xl px-4 text-center text-base text-subtle-foreground sm:px-6">
            {copy.relevantBids.blurb}
          </p>
          <div className="bidgrid-scroll mt-6 flex snap-x snap-mandatory gap-3 overflow-x-auto px-4 pb-3 sm:px-6">
            {copy.relevantBids.cards.map((bid) => (
              <article
                key={bid.ea}
                className="min-w-[260px] snap-start rounded-md border border-[#26354f] bg-[#141d30] p-4 sm:min-w-[300px]"
              >
                <div className="flex items-center justify-between">
                  <h3 className="font-mono text-sm font-semibold text-foreground">{bid.ea}</h3>
                  <span className="rounded-full bg-[#1d4ed8]/30 px-2 py-1 text-xs font-medium text-[#60a5fa]">
                    {bid.match}
                  </span>
                </div>
                <div className="mt-3 flex items-center gap-2 text-xs text-[#8ea0bd]">
                  <span>{bid.date}</span>
                  <span aria-hidden="true">·</span>
                  <span>{bid.distance}</span>
                </div>
                <p className="mt-4 truncate text-sm text-[#b7c0d1]">{bid.title}</p>
                <div className="mt-3 flex items-end justify-between border-t border-[#26354f] pt-3">
                  <span className="text-xs text-[#8ea0bd]">Low bid</span>
                  <span className="font-mono text-sm font-semibold text-foreground">{bid.lowBid}</span>
                </div>
              </article>
            ))}
          </div>
        </section>

        {/* Agent performance */}
        <section className="mx-[-1rem] border-y border-[#26354f] bg-[#10182a] px-4 py-10 text-center sm:mx-[-1.5rem] sm:px-6 lg:mx-0 lg:rounded-lg lg:border">
          <h2 className="text-2xl font-semibold tracking-tight sm:text-3xl">
            {copy.performance.headline}
          </h2>
          <p className="mx-auto mt-4 max-w-4xl text-base text-[#b7c0d1] sm:text-lg">
            {copy.performance.subhead}
          </p>
          <dl className="mt-8 grid grid-cols-1 gap-x-12 gap-y-8 sm:grid-cols-2">
            {copy.performance.metrics.map((metric) => (
              <div key={metric.label}>
                <dd
                  className={cn(
                    'text-3xl font-semibold tracking-tight',
                  )}
                >
                  <span className="text-[#b7c0d1]">{metric.before}</span>
                  <span className="mx-2 text-[#b7c0d1]" aria-hidden="true">→</span>
                  <span className={metric.label === 'Total estimate error' ? 'text-[#20d6a3]' : undefined}>
                    {metric.after}
                  </span>
                </dd>
                <dt className="mt-5 text-lg font-semibold">{metric.label}</dt>
                {metric.detail && (
                  <p className="mt-2 text-base text-[#b7c0d1]">{metric.detail}</p>
                )}
              </div>
            ))}
          </dl>
          <p className="mt-8 text-sm text-[#b7c0d1]">
            {copy.performance.sampleNote}
          </p>
        </section>
        {/* Data figures */}
        <section className="border-t py-12">
          <h2 className="text-2xl font-bold text-foreground sm:text-3xl">{copy.data.eyebrow}</h2>
          <dl className="mt-6 grid grid-cols-2 gap-6 sm:grid-cols-4">
            {copy.data.figures.map((figure) => (
              <div key={figure.label} className="flex flex-col-reverse gap-1">
                <dt className="text-sm text-subtle-foreground">{figure.label}</dt>
                <dd className="text-2xl font-semibold tracking-tight">{figure.value}</dd>
              </div>
            ))}
          </dl>
        </section>

        {/* Closing call to action */}
        <section className="border-t py-16">
          <h2 className="text-2xl font-semibold tracking-tight text-balance">{copy.closing.headline}</h2>
          <LoginButton className="mt-6" />
        </section>
      </main>
    </div>
  )
}
