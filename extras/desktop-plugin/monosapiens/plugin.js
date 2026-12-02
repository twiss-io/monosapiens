/**
 * Mono Sapiens dashboard page for the Hermes desktop app.
 *
 * Shows any of the vault's dashboard styles (dashboard/<style>.html, written by
 * build_dashboard.py) inside a sandboxed frame, with a style picker. Reads files
 * only through a folder the user grants once (ctx.files).
 */
import { Button, ROUTES_AREA, SIDEBAR_NAV_AREA, PALETTE_AREA, host, useQuery } from '@hermes/plugin-sdk'
import { useEffect, useState } from 'react'
import { jsx, jsxs } from 'react/jsx-runtime'

const ID = 'monosapiens'
const PATH = '/monosapiens'
const STYLES = [
  ['wheel', 'Flywheel'], ['command', 'Command Center'], ['today', 'Today'], ['constellation', 'Constellation'],
  ['journey', 'Journey'], ['vision', 'Vision Board'], ['scorecard', 'Scorecard'], ['quest', 'Quest'],
  ['garden', 'Garden'], ['broadsheet', 'Broadsheet']
]
let CTX = null

async function vaultFolder() {
  if (!CTX?.files?.folders) return null
  const list = await CTX.files.folders()
  return list && list[0] ? list[0] : null
}

async function getPref() {
  try { return (await CTX?.storage?.get?.('style')) || null } catch { return null }
}
async function setPref(v) {
  try { await CTX?.storage?.set?.('style', v) } catch {}
}

async function load(style) {
  const folder = await vaultFolder()
  if (!folder) return { state: 'no-folder' }
  const meta = await CTX.files.readText(folder.id, 'dashboard/data.json')
  if (!meta.ok) return { state: 'no-data', folder }
  let data = {}
  try { data = JSON.parse(meta.text) } catch {}
  const listing = await CTX.files.list(folder.id, 'dashboard')
  const have = new Set((listing.ok ? listing.entries : []).map(e => e.name))
  const available = STYLES.filter(([id]) => have.has(id + '.html'))
  const chosen = [style, data.dashboard, 'wheel'].find(s => s && have.has(s + '.html')) || (available[0] || [])[0]
  if (!chosen) return { state: 'no-data', folder }
  const page = await CTX.files.readText(folder.id, `dashboard/${chosen}.html`)
  if (!page.ok) return { state: 'no-data', folder }
  return { state: 'ok', folder, html: page.text, chosen, available, defaultStyle: data.dashboard || 'wheel', built: data.built }
}

function Page() {
  const [style, setStyle] = useState(null)
  useEffect(() => { getPref().then(v => v && setStyle(v)) }, [])
  const q = useQuery({ queryKey: [ID, 'page', style], queryFn: () => load(style), refetchInterval: 20000 })
  const r = q.data

  const grant = async () => {
    const picked = await CTX.files.requestFolder()
    if (picked?.ok) q.refetch()
  }

  if (!r) return jsx('div', { className: 'p-6 text-sm text-(--ui-text-tertiary)', children: 'Loading Mono Sapiens…' })

  if (r.state !== 'ok') {
    const msg = r.state === 'no-folder'
      ? 'Give the dashboard read access to your vault folder (usually ~/monosapiens) once. You can revoke it in Capabilities → Plugins.'
      : 'No dashboard yet. Ask your Mono Sapiens to "rebuild the dashboard".'
    return jsxs('div', {
      className: 'flex h-full flex-col items-start gap-3 p-6',
      children: [
        jsx('div', { className: 'text-lg font-medium', children: 'Mono Sapiens' }),
        jsx('div', { className: 'max-w-md text-sm text-(--ui-text-secondary)', children: msg }),
        r.state === 'no-folder'
          ? jsx(Button, { onClick: grant, children: 'Choose vault folder' })
          : jsx(Button, { variant: 'outline', onClick: () => q.refetch(), children: 'Check again' })
      ]
    })
  }

  const pick = v => { setStyle(v); setPref(v) }

  return jsxs('div', {
    className: 'flex h-full flex-col',
    children: [
      jsxs('div', {
        className: 'flex flex-wrap items-center gap-2 border-b border-(--ui-stroke-secondary) px-3 py-2 text-xs',
        children: [
          jsx('span', { className: 'font-medium', children: 'Mono Sapiens' }),
          jsx('span', { className: 'text-(--ui-text-tertiary)', children: 'View' }),
          jsx('select', {
            value: r.chosen,
            onChange: e => pick(e.target.value),
            className: 'rounded-md border border-(--ui-stroke-secondary) bg-transparent px-2 py-1 text-xs',
            children: r.available.map(([id, name]) => jsx('option', { value: id, children: name + (id === r.defaultStyle ? ' (default)' : '') }, id))
          }),
          jsx('div', { className: 'flex-1' }),
          jsx('span', { className: 'text-(--ui-text-tertiary)', children: r.built ? 'Built ' + r.built : '' }),
          jsx(Button, {
            size: 'sm', variant: 'outline',
            onClick: () => CTX?.os?.openExternal?.('file://' + r.folder.path + '/dashboard/gallery.html'),
            children: 'All styles'
          }),
          jsx(Button, {
            size: 'sm', variant: 'outline',
            onClick: () => CTX?.os?.openExternal?.('file://' + r.folder.path + '/dashboard/' + r.chosen + '.html'),
            children: 'Open in browser'
          })
        ]
      }),
      jsx('iframe', {
        key: r.chosen,
        title: 'Mono Sapiens dashboard',
        sandbox: 'allow-scripts',
        srcDoc: r.html,
        className: 'block w-full flex-1 border-0',
        style: { minHeight: 0 }
      })
    ]
  })
}

export default {
  id: ID,
  name: 'Mono Sapiens',
  register(ctx) {
    CTX = ctx
    ctx.register({ id: 'page', area: ROUTES_AREA, data: { path: PATH }, render: () => jsx(Page, {}) })
    ctx.register({ id: 'nav', area: SIDEBAR_NAV_AREA, data: { path: PATH, label: 'Mono Sapiens', codicon: 'pie-chart' } })
    ctx.register({
      id: 'open',
      area: PALETTE_AREA,
      data: { id: 'monosapiens.open', label: 'Open Mono Sapiens dashboard', keywords: ['mono', 'sapiens', 'pillars', 'life', 'dashboard'], run: () => host.navigate(PATH) }
    })
  }
}
