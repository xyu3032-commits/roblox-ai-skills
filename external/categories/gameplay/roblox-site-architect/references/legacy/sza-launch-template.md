# Survive Zombie Arena — Site Launch Execution Reference

## Project Information
```
Game: Survive Zombie Arena
Developer: Nectarforge Studios
Game ID: 114204398207377
Release Date: 2025-12-13
Visits: 170.8M visits
Domain: {site-domain}.net
Temporary CF Pages: https://a1121481.{project-name}.pages.dev
```

## Keyword Research Findings (Step 1)

### High-Demand Keywords
| Keyword | Competition | Priority |
|--------|--------|--------|
| survive zombie arena codes | High | P0 |
| survive zombie arena tier list | Medium | P0 |
| survive zombie arena best class | Medium | P0 |
| survive zombie arena beginner guide | Low | P0 |
| survive zombie arena weapons | Low | P1 |
| survive zombie arena wave guide | Low | P1 |
| survive zombie arena loadout | Low | P1 |
| survive zombie arena necromancer | Low | P1 |
| survive zombie arena credits | Low | P1 |

### Competitor Analysis
| Competitor | URL | Weakness |
|------|-----|------|
| {site-domain}.com (wiki) | {site-domain}.com | Has home page but lacks structured guides |
| IGN Wiki | ign.com/survive-zombie-arena-roblox | Only has codes |
| games.gg | games.gg/roblox/guides | No dedicated codes page |
| ProGameGuides | progameguides.com | No armory/weaponry |

## Route Architecture (Hub + Spoke)
```
/                           Home page
/codes                      Codes List ✅
/classes                    Class Overview ✅
/classes/[slug]             Class Detail ×9 ✅
/tier-list                  Tier List ✅
/weapons                    Weapon List ✅
/wave-guide                 Wave Guide ✅
/loadouts                   Build Recommendations ✅
/credits-guide              Credits Route ✅
/beginner-guide             Beginner Guide ✅
/updates                    Version Updates ✅
/about                      About Page ✅
/terms                      Terms of Service ✅
/privacy-policy             Privacy Policy ✅
/sitemap.xml                ✅
/robots.txt                 ✅
/not-found.tsx              404 ✅
```

## Tech Stack
- Next.js 15 App Router + `output: 'export'`
- Tailwind CSS v4 (`@tailwindcss/postcss`)
- TypeScript
- Cloudflare Pages (`wrangler pages deploy`)
- Project path: `<project-root>`

## Key Pitfalls (Encountered)

### 1. `yield` is a JS reserved word
In `data.ts`, object properties cannot use `yield`, which throws `Expected '</', got 'yield'`. Use `amount` instead.

### 2. `sitemap.ts` missing `export const dynamic = 'force-static'`
In Next.js App Router + `output: export` mode, sitemap and robots routes must have this export, otherwise build fails.

### 3. `robots.txt` cannot use `robots.ts` (App Router)
App Router's `robots.ts` requires extra configuration under `output: export` mode. Placing directly in `public/robots.txt` is simpler.

### 4. Tailwind v4 requires `@tailwindcss/postcss`
`postcss.config.mjs` must use `@tailwindcss/postcss` (not `tailwindcss/postcss`), and `package.json` must correspondingly add `@tailwindcss/postcss: ^4.0.0`.

### 5. 404 page filename must be `not-found.tsx`
Not `404.tsx`. Next.js App Router uses `not-found.tsx` to handle 404.

## Deployment Commands
```bash
cd <project-root>

# Create Cloudflare Pages project for the first time
npx wrangler pages project create {project-name} --production-branch=main

# Deploy (on every update)
npx wrangler pages deploy out/ --project-name={project-name}

# Custom domain binding (requires manual operation in Cloudflare Dashboard)
# Pages → {project-name} → Custom domains → Add {site-domain}.net
# CNAME points to: a1121481.{project-name}.pages.dev
```

## Verification Commands
```bash
# All pages return HTTP 200
for page in codes tier-list classes weapons wave-guide loadouts credits-guide beginner-guide updates about terms privacy-policy; do
  echo -n "$page: "; curl -s -o /dev/null -w "%{http_code}" "https://a1121481.{project-name}.pages.dev/$page"
done

# sitemap contains all pages
curl -s https://a1121481.{project-name}.pages.dev/sitemap.xml | grep -o '<loc>[^<]*</loc>' | wc -l
# Should output 26+
```

## Sitemap Content (26 pages)
- 13 static routes
- 9 class detail pages (`/classes/[slug]`)
- 4 weapon detail pages (`/weapons/[slug]`) — Note: `weapons/[slug]` was not implemented this time, direct access available via `/weapons` overview page

## data.ts Structure
```ts
export const GAME_CONFIG = { seo, stats, links }
export const ACTIVE_CODES = [{ code, reward, source, reliability }]
export const EXPIRED_CODES = [{ code, reward, expired }]
export const CLASSES = [{ slug, name, rarity, description, soloTier, teamTier, abilities, bestFor }]
export const WEAPONS = [{ slug, name, type, damage, fireRate, magSize, unlockWave, tier }]
export const WAVE_STRATEGY = { early, mid, late }
export const LOADOUTS = [{ slug, name, description, class, weapons, upgrades, creditsGoal, tier }]
```

## Footer Navigation Template
```tsx
<Link href="/about">About</Link>
<Link href="/terms">Terms</Link>
<Link href="/privacy-policy">Privacy</Link>
```
