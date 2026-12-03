/**
 * BidGrid RFI benchmark runner (Step 3). Called by eval/benchmark/src/run.py.
 *
 * Reads JSON jobs, one per line, on stdin and writes one JSON result per line on stdout, in input order.
 * Mirrors app/api/build/route.ts: same model, SYSTEM_PROMPT, tool descriptions and schemas, server-side
 * execute logic and 8-step cap, over scraper/data/bidgrid.db (dbEstimator / catalog-db / queryDb), not
 * the bundled data that eval/harness/agent.ts uses.
 *
 * Deviations from the live route, all listed in frozen_config.txt:
 *  - Draft-editing client tools (addLineItem, updateLineItem, removeLineItem, updateProjectScope,
 *    showSegment) are not offered.
 *  - checkEstimate is not offered: it only reviews the in-app draft, which is empty here.
 *  - The first-message tool gate is not applied (this is a one-shot review, not a chat).
 *  - A schedule-review / answer task prompt is appended to the system prompt.
 *  - If the agent uses all 8 steps without producing JSON, one extra no-tool call asks for the final
 *    JSON (logged as forcedFinal).
 *
 * Run from the repo root:  npx tsx eval/benchmark/src/runner.ts < jobs.jsonl > results.jsonl
 */
import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import readline from 'node:readline'
import { anthropic } from '@ai-sdk/anthropic'
import { generateText, isStepCount, tool, type ModelMessage } from 'ai'
import Database from 'better-sqlite3'
import {
  computeQuantityInput,
  locatePostmilesInput,
  queryBidsInput,
  searchBiddersInput,
  searchCatalogInput,
  searchComparablesInput,
  searchSimilarProjectsInput,
  TOOL_DESCRIPTIONS,
} from '../../../lib/bidgrid/build-tools'
import { resolveItemDb, searchCatalogDb } from '../../../lib/bidgrid/catalog-db'
import { dbContracts, dbEstimator } from '../../../lib/bidgrid/contracts-db'
import { searchBidders } from '../../../lib/bidgrid/bidders'
import { computeQuantity } from '../../../lib/bidgrid/compute'
import { locatePostmiles } from '../../../lib/bidgrid/postmiles'
import { queryDb, runQueryBids } from '../../../lib/bidgrid/query-bids'
import { formatDistrict } from '../../../lib/bidgrid/format'
import { SYSTEM_PROMPT } from '../../../lib/bidgrid/system-prompt'
import { ITEM_FAMILIES } from '../../../lib/bidgrid/data'

const MODEL_CONFIG = JSON.parse(fs.readFileSync(path.join(process.cwd(), 'eval', 'benchmark', 'config', 'model.json'), 'utf8'))
/** Agent model (frozen config). The live route uses claude-sonnet-5-5; see config/model.json. */
export const MODEL: string = MODEL_CONFIG.agent_model
/** Model for 'raw' jobs (the Mode B judge). */
export const JUDGE_MODEL: string = MODEL_CONFIG.judge_model
// Sampling is not settable on claude-sonnet-5-5 / claude-haiku-5-5 (non-default temperature returns 400). The live route sends
// none, so neither do we; recorded as "API default" in the frozen config.
export const TEMPERATURE = 'api-default'
export const STEP_CAP = 8
export const ENABLED_TOOLS = [
  'queryBids',
  'computeQuantity',
  'searchBidders',
  'locatePostmiles',
  'searchSimilarProjects',
  'searchCatalog',
  'searchComparables',
] as const

// stdout carries only result JSON lines; library logging (e.g. query-bids.ts) goes to stderr.
console.log = (...args: unknown[]) => { process.stderr.write(args.map(String).join(' ') + '\n') }
console.info = console.log

const REPO = process.cwd()
const DB_PATH = path.join(REPO, 'scraper', 'data', 'bidgrid.db')

interface Job {
  key: string
  /** raw = plain call with no BidGrid prompt and no tools (used for the Mode B judge). */
  condition: 'full' | 'llm_only' | 'raw'
  taskPrompt: string
  userMessage: string
  pin: { lat: number; lng: number }
  /** Contract-number tokens from the row (both Caltrans forms); resolved to DB EAs here. */
  excludeTokens: string[]
  /** Optional model override (used only for the labeled Sonnet spot-check). */
  model?: string
}

interface ToolCallLog {
  step: number
  tool: string
  input: unknown
  output: unknown
}

// Load ANTHROPIC_API_KEY from .env.local (same as eval/harness/run.ts).
for (const line of fs.readFileSync(path.join(REPO, '.env.local'), 'utf8').split('\n')) {
  const m = line.match(/^\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$/)
  if (m && !process.env[m[1]]) process.env[m[1]] = m[2].replace(/^["']|["']$/g, '')
}

const norm = (s: string) => s.toUpperCase().replace(/[^0-9A-Z]/g, '')

/** DB EAs whose normalized form starts with any normalized token (e.g. "10-1L600" -> "10-1L6004"). */
function resolveExclusions(tokens: string[]): string[] {
  const toks = tokens.map(norm).filter((t) => t.length >= 5)
  if (!toks.length) return []
  const eas = (queryDb().prepare('SELECT ea FROM contracts').all() as { ea: string }[]).map((r) => r.ea)
  return eas.filter((ea) => toks.some((t) => norm(ea).startsWith(t)))
}

/** Readonly DB copy with the excluded contracts deleted, so raw-SQL queryBids honors the exclusion. */
function filteredDb(excluded: string[]): { db: Database.Database; cleanup: () => void } {
  if (!excluded.length) return { db: queryDb(), cleanup: () => {} }
  const tmp = path.join(os.tmpdir(), `bidgrid-bench-${process.pid}-${Date.now()}-${Math.random().toString(36).slice(2)}.db`)
  fs.copyFileSync(DB_PATH, tmp)
  const w = new Database(tmp)
  for (const [table, col] of [
    ['contracts', 'ea'],
    ['bidders', 'contract_ea'],
    ['line_items', 'contract_ea'],
    ['contract_families', 'contract_ea'],
    ['locations', 'contract_ea'],
  ] as const) {
    const stmt = w.prepare(`DELETE FROM ${table} WHERE ${col} = ?`)
    for (const ea of excluded) stmt.run(ea)
  }
  w.close()
  const db = new Database(tmp, { readonly: true })
  return { db, cleanup: () => { db.close(); try { fs.unlinkSync(tmp) } catch { /* ignore */ } } }
}

export function llmOnlySystemPrompt(): string {
  const tpl = fs.readFileSync(path.join(REPO, 'eval', 'benchmark', 'prompts', 'system_llm_only.md'), 'utf8')
  return tpl.replace('{{ITEM_FAMILIES}}', ITEM_FAMILIES.join('\n'))
}

function buildTools(pin: Job['pin'], excludeEas: string[], db: Database.Database) {
  const est = dbEstimator()
  const excludedSet = new Set(excludeEas)
  return {
    queryBids: tool({
      description: TOOL_DESCRIPTIONS.queryBids,
      inputSchema: queryBidsInput,
      execute: async ({ sql, purpose }) => runQueryBids(db, sql, purpose),
    }),
    computeQuantity: tool({
      description: TOOL_DESCRIPTIONS.computeQuantity,
      inputSchema: computeQuantityInput,
      execute: async (input) => computeQuantity(input),
    }),
    searchBidders: tool({
      description: TOOL_DESCRIPTIONS.searchBidders,
      inputSchema: searchBiddersInput,
      execute: async ({ itemFamilies, itemCode, radiusMi }) =>
        searchBidders(dbContracts().filter((c) => !excludedSet.has(c.ea)), pin, { itemFamilies, itemCode, radiusMi }),
    }),
    locatePostmiles: tool({
      description: TOOL_DESCRIPTIONS.locatePostmiles,
      inputSchema: locatePostmilesInput,
      execute: async (input) => locatePostmiles(input, pin),
    }),
    searchSimilarProjects: tool({
      description: TOOL_DESCRIPTIONS.searchSimilarProjects,
      inputSchema: searchSimilarProjectsInput,
      execute: async ({ itemFamilies }) => {
        const projects = est.describeSimilarProjects(pin, itemFamilies ?? [], { limit: 5, excludeEas })
        if (projects.length === 0) return { error: 'No similar past projects found near this location.' }
        return { projects }
      },
    }),
    searchCatalog: tool({
      description: TOOL_DESCRIPTIONS.searchCatalog,
      inputSchema: searchCatalogInput,
      execute: async ({ description, unit, itemFamily }) => {
        const candidates = searchCatalogDb(description, { unit, family: itemFamily, limit: 5 })
        if (candidates.length === 0) return { error: `No catalog items match "${description}".` }
        return { candidates }
      },
    }),
    searchComparables: tool({
      description: TOOL_DESCRIPTIONS.searchComparables,
      inputSchema: searchComparablesInput,
      execute: async ({ itemFamily, quantity, itemCode }) => {
        const item = resolveItemDb(itemFamily, { itemCode })
        // No draft list here, so lump sums get no reference total (same as an empty list in the route).
        const isLS = item?.unit === 'LS'
        const estimate = item
          ? est.estimateItem(pin, item.code, quantity, {
              excludeEas,
              ...(isLS ? { referenceTotal: null, referenceFamilies: [itemFamily] } : {}),
            })
          : null
        if (!estimate) return { error: `No catalog item found in ${itemFamily}.` }
        return {
          itemCode: estimate.item.code,
          description: estimate.item.description,
          unit: estimate.item.unit,
          comparableCount: estimate.comparables.length,
          p25: estimate.p25,
          p50: estimate.p50,
          p75: estimate.p75,
          comparables: estimate.comparables.slice(0, 10).map((c) => ({
            ea: c.ea,
            bidDate: c.bidDate,
            quantity: c.quantity,
            miles: Math.round(c.miles),
            escalatedUnitPrice: Math.round(c.escalatedPrice * 100) / 100,
          })),
        }
      },
    }),
  }
}

function hasJson(text: string): boolean {
  return /\{[\s\S]*\}/.test(text)
}

async function runJob(job: Job) {
  const t0 = Date.now()
  const excludeEas = job.condition === 'full' ? resolveExclusions(job.excludeTokens) : []
  const toolCalls: ToolCallLog[] = []
  let system: string
  let systemDynamic: string | null = null
  let filtered: { db: Database.Database; cleanup: () => void } | null = null
  let pinContext: string | null = null

  if (job.condition === 'full') {
    const county = dbEstimator().pinArea(job.pin)
    pinContext = `Pin: ${job.pin.lat.toFixed(4)}, ${job.pin.lng.toFixed(4)} — in ${county.name} County (${county.code}), ${formatDistrict(county.district)}.${
      county.miles > 40 ? ` (Nearest project data is ~${Math.round(county.miles)} mi away, so comparables may be sparse.)` : ''
    }`
    // Stable part first (cached with the tool list); the per-row pin line goes after the cache breakpoint.
    system = `${SYSTEM_PROMPT}\n\n${job.taskPrompt}`
    systemDynamic = pinContext
  } else if (job.condition === 'llm_only') {
    system = `${llmOnlySystemPrompt()}\n\n${job.taskPrompt}`
  } else {
    system = job.taskPrompt
  }

  const usage = { inputTokens: 0, outputTokens: 0, cacheReadTokens: 0, cacheWriteTokens: 0 }
  const addUsage = (u: any) => {
    if (!u) return
    usage.inputTokens += u.inputTokens ?? 0
    usage.outputTokens += u.outputTokens ?? 0
    usage.cacheReadTokens += u.inputTokenDetails?.cacheReadTokens ?? u.cachedInputTokens ?? 0
    usage.cacheWriteTokens += u.inputTokenDetails?.cacheWriteTokens ?? 0
  }

  const model = job.condition === 'raw' ? JUDGE_MODEL : (job.model ?? MODEL)
  // Prompt caching is cost-only: the model sees the same text. Tools + stable system text are cached.
  const instructions = [
    { role: 'system' as const, content: system, providerOptions: { anthropic: { cacheControl: { type: 'ephemeral' as const } } } },
    ...(systemDynamic ? [{ role: 'system' as const, content: systemDynamic }] : []),
  ]

  try {
    let text = ''
    let steps = 0
    let finishReason = 'unknown'
    let forcedFinal = false
    const prompt: ModelMessage[] = [{ role: 'user', content: job.userMessage }]

    if (job.condition === 'full') {
      filtered = filteredDb(excludeEas)
      const result = await generateText({
        model: anthropic(model),
        system: instructions,
        messages: prompt,
        stopWhen: isStepCount(STEP_CAP),
        tools: buildTools(job.pin, excludeEas, filtered.db),
      })
      result.steps.forEach((s, i) => {
        const results = new Map((s.toolResults ?? []).map((r: any) => [r.toolCallId, r.output ?? r.result]))
        for (const c of s.toolCalls ?? []) {
          toolCalls.push({ step: i + 1, tool: c.toolName, input: (c as any).input ?? (c as any).args, output: results.get(c.toolCallId) ?? null })
        }
      })
      addUsage(result.totalUsage ?? result.usage)
      text = result.text
      steps = result.steps.length
      finishReason = result.steps.at(-1)?.finishReason ?? 'unknown'
      if (!hasJson(text)) {
        forcedFinal = true
        const final = await generateText({
          model: anthropic(model),
          system: instructions,
          messages: [
            ...prompt,
            ...result.response.messages,
            { role: 'user', content: 'Your tool budget is used up. Return the final JSON now, using what you have found.' },
          ],
        })
        addUsage(final.usage)
        text = final.text
      }
    } else {
      const result = await generateText({ model: anthropic(model), ...(system ? { system: instructions } : {}), messages: prompt })
      addUsage(result.usage)
      text = result.text
      steps = 1
      finishReason = result.finishReason
    }

    return {
      key: job.key,
      ok: true,
      model,
      temperature: TEMPERATURE,
      condition: job.condition,
      text,
      steps,
      hitCap: job.condition === 'full' && steps >= STEP_CAP,
      forcedFinal,
      finishReason,
      toolCalls,
      excludedEas: excludeEas,
      pinContext,
      usage,
      ms: Date.now() - t0,
    }
  } catch (err) {
    return {
      key: job.key,
      ok: false,
      condition: job.condition,
      error: err instanceof Error ? err.message : String(err),
      toolCalls,
      usage,
      ms: Date.now() - t0,
    }
  } finally {
    filtered?.cleanup()
  }
}

async function main() {
  if (process.argv.includes('--describe')) {
    // Used by freeze.py to hash the exact prompts and tool config.
    const est = dbEstimator()
    void est
    process.stdout.write(
      JSON.stringify({
        model: MODEL,
        judgeModel: JUDGE_MODEL,
        temperature: TEMPERATURE,
        stepCap: STEP_CAP,
        enabledTools: ENABLED_TOOLS,
        toolDescriptions: Object.fromEntries(ENABLED_TOOLS.map((t) => [t, TOOL_DESCRIPTIONS[t]])),
        systemPromptFull: SYSTEM_PROMPT,
        systemPromptLlmOnly: llmOnlySystemPrompt(),
        dbPath: path.relative(REPO, DB_PATH),
      }) + '\n',
    )
    return
  }
  const concurrency = Number(process.env.BENCH_CONCURRENCY ?? 4)
  const rl = readline.createInterface({ input: process.stdin })
  const jobs: Job[] = []
  for await (const line of rl) if (line.trim()) jobs.push(JSON.parse(line))
  const results: unknown[] = new Array(jobs.length)
  let next = 0
  let written = 0
  const flush = () => {
    while (written < jobs.length && results[written] !== undefined) {
      process.stdout.write(JSON.stringify(results[written]) + '\n')
      written++
    }
  }
  await Promise.all(
    Array.from({ length: Math.min(concurrency, jobs.length) }, async () => {
      while (next < jobs.length) {
        const i = next++
        results[i] = await runJob(jobs[i])
        process.stderr.write(`[runner] ${jobs[i].key} done\n`)
        flush()
      }
    }),
  )
  flush()
}

main().catch((e) => {
  process.stderr.write(String(e?.stack ?? e) + '\n')
  process.exit(1)
})
