# Dashboard template contract

Every Mono Sapiens dashboard is ONE self-contained HTML file in this folder, named `<id>.html`.
`build_dashboard.py` replaces the literal token `__DATA__` with the vault's data as a JSON object
(write it as `const D = __DATA__;` inside a `<script>`). Nothing else is templated.

## Hard rules

1. **Offline and private.** No network requests at all: no CDN scripts, no web fonts, no images from URLs,
   no analytics. Use system fonts (`-apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`,
   `ui-monospace, Menlo, monospace`, `Georgia, "Times New Roman", serif`). Draw with inline SVG, canvas or CSS.
2. **Self-contained.** All CSS and JS inline. Plain JS, no build step.
3. **Escape everything.** Every string from `D` goes through an escape helper before `innerHTML`
   (`const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))`).
4. **Empty vaults must look intentional.** A fresh install has scores `null`, 0 answers, no people,
   no deals, no milestones, no journal, empty `north_star`/`focus`, `last_journal: {}`. Show friendly
   empty states that tell the person what to say to their clone (e.g. "Say *let's do onboarding*").
   Never show `undefined`, `NaN`, `null`, or broken layouts.
5. **Banner.** If `D.setup !== 'done'` show a slim note: *Setup not finished, say "set me up".*
   Else if `D.onboarding !== 'done'` a slim note about onboarding. If `D.demo` is true show a small
   "Sample data" tag.
6. **Responsive.** Looks good from 600px (a side pane) to 1600px wide. No horizontal scroll.
7. **Motion.** Something animates within the first second (draw-in, count-up, grow), and respect
   `prefers-reduced-motion: reduce`.
8. **Footer** includes `Built <D.built>` and "Private · built from files on this computer".
9. Keep it under ~45 KB.

## Data shape (`D`)

```
built          "Thu 03 Dec 2026, 07:30"
today          "2026-12-03"
alias          "Alex" | ""                    person's name or pseudonym
onboarding     "not-started" | "in-progress" | "done"
setup          "not-started" | "in-progress" | "done"
season         "Season of build…" | ""
vault_version  "1.0"
dashboard      chosen style id
demo           true for sample data
pillars[12]    { id "01".."12", folder, title, gives, governs,
                 score 1-10 | null (person's own rating),
                 answered, total (onboarding answers, total usually 10),
                 notes, filled (notes with real content), updated "YYYY-MM-DD" }
                 order: 01 Faith, 02 Identity, 03 Health, 04 Time, 05 People, 06 Learning,
                 07 Career, 08 Brand, 09 Work, 10 Finance, 11 Lifestyle, 12 Legacy
people_total   int
circles        { weekly: n, monthly: n, quarterly: n, yearly: n, archive: n }
due[]          { name, circle, last_met, next_touch, days_since | null }   people to reach
birthdays[]    { name, date, in_days }                                     next 30 days
deals[]        { title, status "open", decide_by "" | "YYYY-MM-DD" }       open deals
deals_total    int
milestones[]   { text, done bool, pillar "03" | "", target "2027-06" | "" }
journal        { "YYYY-MM-DD": energy 1-10 (0 if not recorded) }          last 84 days
streak         consecutive journal days up to today
budget[]       { name, hours (planned/week), actual (hours | null) }      168-hour week
actual_week    "2026-W48" | ""
recent[]       { path, when }                                             recently changed files
inbox          int, unsorted items
north_star[]   { area "Health & longevity", text "I am extremely healthy…" }
focus[]        up to 5 strings, this season's focus
last_journal   { date, energy, excerpt } | {}
```

## Previewing

```
python3 preview.py --data sample   # writes $TMPDIR/ms-preview-sample/<id>.html
python3 preview.py --data empty    # fresh-vault version
```
