# 🎚️ Scoring parameters

[← Back to Rank jobs](rank-jobs.md)

Every rule the fit score (0–100) uses, its points, and where you can change it.
"Code" means it lives in `scripts/score_jobs.py`: ask Claude to change it.

The score measures **fit only**: your skills, the title, your years, the place.
Whether you **can** take the job at all (right to work, spoken language) is a yes/no check, not points:
see [Blockers](#2-blockers-yes-or-no-not-points).

## 1. The four parts (points you gain)

Each part has a maximum. Change the maximums in `[scoring.points]` in
[`preferences.toml`](../profile-template/preferences.toml) to give a part more or less importance.
The total still stops at 100. After a change, run `python scripts/score_jobs.py --rescore`.

| Part | Default max | Setting |
|---|---|---|
| Stack (your skills) | 50 | `[scoring.points] stack` |
| Title | 20 | `[scoring.points] title` |
| Experience (years) | 15 | `[scoring.points] experience` |
| Location | 15 | `[scoring.points] location` |

Example: `stack = 60` makes skills count more. `location = 5` makes the country count a third as much.

The tables below show each part on the scale the rules are written in. Your settings scale them:
with `stack = 50`, a rule worth 40 of the stack's 40 points gives 50.

### Stack (rules out of 40)

| Rule | Points | Where to change |
|---|---|---|
| Core skills found in what the job asks for: 1 / 2 / 3 / 4+ | 12 / 20 / 26 / 30 | Skills: `[stack] core`. Points: code |
| One of those core skills is the job's programming language (Java, Scala…) | +4 (core part stops at 32) | Code |
| Each "new challenge" skill, or a core skill only in "nice to have" | +2 each, up to 8 | Skills: `[stack] stretch` |

### Title (rules out of 20)

| Title | Points |
|---|---|
| Strong: backend, data, platform, streaming… | 20 |
| Plain "Software Engineer" where the work is backend | 18 |
| Plain "Software Engineer", or SRE / DevOps | 14 |
| Adjacent (full stack, ML…) | 8 |
| Anything else | 6 |

Which words count as strong / generic / adjacent: code.

### Experience (rules out of 15)

`years_experience` in [`answers.toml`](../profile-template/answers.toml) is your number of years.

| The job asks for | Points |
|---|---|
| Your years or fewer | 15 |
| No years stated, mid-level title ("Software Engineer II") | 13 |
| No years stated, other title | 10 (9 for "Senior") |
| Up to 2 years more, and the posting says it's flexible | 12 |
| 1 year more | 8 |
| 2–3 years more | 3 |
| More than that | 0 |

### Location (rules out of 15)

| Where | Points | Setting |
|---|---|---|
| Top country or city | 15 | `[locations] tier1`, `tier1_cities` |
| Remote in Europe | 12 | Code |
| Second-choice country or city | 11 | `[locations] tier2`, `tier2_cities` |
| Remote anywhere | 10 | Code |
| Your current countries | 6 | `[locations] also_current` |
| Anywhere else | 3 | Code |

## 2. Blockers (yes or no, not points)

A job you can't take is marked **blocked**, with the reason. Its score doesn't change (it still shows how
well it fits), but it's never queued, and the dashboard hides it (filter "Blocked" to see them).

| Blocker | Setting |
|---|---|
| You need a visa there, and the posting says "no sponsorship" | `[visa] citizenship`, `also_allowed` |
| It requires a spoken language you can't work in | `[search] languages_spoken` |

**Where you need a visa** comes from your passports: `[visa] citizenship`, e.g. `["Germany"]`.

| Your citizenship | No visa needed in |
|---|---|
| An EU/EEA country or Switzerland (e.g. Germany) | All EU/EEA countries, Switzerland, "Remote Europe" jobs, and "Remote anywhere" |
| Any other (e.g. India) | Only your own countries, and "Remote anywhere" |
| Plus `[visa] also_allowed` | Places where you already have the right to work (green card, permanent residence…) |

A posting where you need a visa that says nothing about it isn't blocked: the reasons show
`visa: sponsorship unclear`, so you can check before applying.

**Spoken languages:** "Japanese **or** English" needs only one, so it's fine if you work in English.
"English **and** Japanese" needs both, so it's blocked if Japanese isn't in your list.
Only what the job requires counts: "Japanese is a plus" or a "Preferred" list doesn't block anything.

## 3. Penalties (points you lose)

| Rule | Points | Setting |
|---|---|---|
| Requires years of a programming language you don't use | −20 | `[stack] languages` |
| Requires a programming language you don't use (no years) | −15, or −10 if it's in `[stack] stretch` | `[stack] languages`, `stretch` |
| The posting accepts one of your languages instead | no penalty | — |
| Specialist area (security, ML infrastructure…) | −25 | `[domains.*]`, `[scoring] domain_penalty`, `domain_min_keywords` |
| "Senior" title, per gap with your CV | −8 per gap | `[scoring] senior_penalty`, `senior_min_core` |

Senior gaps: not a backend/data/platform role · fewer than `senior_min_core` of your core skills ·
2+ years more than you have · a programming language you don't use.

## 4. Which jobs get queued

| Rule | Default | Setting |
|---|---|---|
| Lowest score to queue | 70 | `[autopilot] min_score` |
| Jobs queued per day | 15 | `[autopilot] queue_per_day` |
| Only jobs found in the last N days, today's first | 7 | `[autopilot] max_age_days` |
| Per company, per day | 2 | Code |
| Same role in several cities | queued once | Code |
| Company that limits applications | its own minimum | `min_score` on the company in [`companies.toml`](../profile-template/companies.toml) |
| Only jobs worth it money-wise | off | `[autopilot] worth_it_filter` ([worth-it](worth-it.md)) |

**Companies that limit applications.** Some companies only accept a few applications per person
(for example "3 in any 90 days"). Add `min_score = 90` to that company in `companies.toml`, so only
its best matches use up your applications:

```toml
[[company]]
name = "ExampleCorp"
ats = "greenhouse"
slug = "examplecorp"
min_score = 90  # max 3 applications per 90 days
```

## Checking a change

| Command | What it does |
|---|---|
| `python scripts/score_jobs.py --explain 42` | The score of job #42, why, and what blocks it |
| `python scripts/score_jobs.py --rescore --show 25` | Score everything again and show the top 25 |
| `python scripts/score_jobs.py --selftest` | Check the rules still work |
