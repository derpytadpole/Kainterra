# Kainterra: CI/CD project report

DEVASC Project Activity: design and implement an automated testing process.

## 1. Problem

Four of us push to one GitHub repository (Kainterra, a Flask app that gets food-place directions from the GraphHopper API). Manual code review does not catch every break, and some problems only appear once the app runs, which leads to long troubleshooting sessions. We want GitHub to test every change automatically and to block a merge unless every test passes.

## 2. Features chosen from the backlog

The backlog is in the README. We chose two items:

| Backlog item | What we built |
|---|---|
| Compare walk / bike / drive times side by side | `POST /api/compare` |
| Multi-stop food crawls (GraphHopper supports several points) | `POST /api/crawl` |

### Objectives

**Compare route types** (`POST /api/compare`)
- Given a start and a food place, return Walk, Bike and Drive distance and travel time in one response, in the chosen unit (km or mi).
- If one route type has no route (for example no bike path), that option carries an `error` message and the others still return. Only when all three fail does the endpoint return an error.
- Uses the same input validation and the same route cache as `/api/route`.

**Food crawl** (`POST /api/crawl`)
- Given a start and 1 to 5 food places, return one trip that visits them in order: total distance and time, the time and distance of each leg, and the map line.
- Rejects an empty list, more than 5 stops, duplicates, unknown places, or two identical stops in a row.

### Why these features

- **They are logic-heavy and easy to break.** They combine several GraphHopper calls and merge the results, so a future change to `routing_api.py` or the validation could break them without anyone noticing. That is the kind of change automated tests catch.
- **They are testable without the paid or keyed service.** The tests replace the GraphHopper call with fake data, so CI needs no secret API key and never uses up our free credits.
- **They are on our own backlog** and give users something real: comparing options before leaving, and planning a trip that covers several places.

Only the API is built. The page (`static/js/app.js`) does not call these endpoints yet, so the backlog items stay open for the UI.

While adding them, the "validate the start and destination" code that `/api/route` already had was moved into a shared helper, `trip_points()`, so all three endpoints validate the same way. The existing `/api/route` tests confirm its behavior did not change.

## 3. Automated testing process

### Design

```
 developer pushes / opens a pull request
                 |
                 v
     GitHub Actions starts  .github/workflows/ci.yml
                 |
     for Python 3.11 and Python 3.12 (in parallel):
        checkout  ->  install requirements-dev.txt
                  ->  compile every .py file
                  ->  pytest (68 tests, no network, no API key)
                 |
   all green  -> pull request can be merged
   any red    -> merge is blocked (branch protection on main)
```

### Tools considered

| Tool | Verdict |
|---|---|
| **GitHub Actions** (chosen) | Built into GitHub, no server to run, config lives in the repo (`ci.yml`), integrates with required status checks. |
| Jenkins | Powerful, but we would have to host and maintain a server and a webhook. Too much overhead for a four-person project. |
| CircleCI | Good hosted option, but needs another account and config file with no benefit over Actions here. |

### What is tested (`tests/`)

| File | What it covers |
|---|---|
| `test_places.py` | Place data: required fields, unique ids, valid budgets, coordinates near UST, `get_place`, food types, `filter_places` |
| `test_routing_api.py` | Unit conversion, `[lng,lat]` to `[lat,lng]` flip, route caching, missing-key error, **compare**, **crawl**, empty-route error |
| `test_api.py` | Flask endpoints: `parse_point` validation, home page, `/api/places` filters, `/api/route` errors, JSON error handling, search/reverse validation, **`/api/compare`**, **`/api/crawl`** |
| `conftest.py` | Fake GraphHopper responses and a Flask test client |

### Test cases for the new features

| Test | Expected result |
|---|---|
| compare returns walk, bike, drive in order | 3 options, labels Walk / Bike / Drive |
| compare uses km or mi | miles distance is smaller than km distance |
| compare when bike fails | bike option has `error`, walk still has `duration` |
| compare when all three fail | error response |
| compare with unknown place, bad unit, empty body | HTTP 400 |
| crawl of 3 places | 3 legs, distances and times added up |
| crawl with 1 place | 1 leg from the start |
| crawl with empty list, non-list, non-strings, duplicates, unknown place, bad profile, bad unit, 6 places | HTTP 400 with an `error` message |
| one crawl leg fails | the whole crawl fails (no partial trip) |

### Requiring the pipeline before merge

The check names are `test (Python 3.11)` and `test (Python 3.12)`. On GitHub: **Settings -> Branches -> Add branch protection rule** for `main`, then turn on:

- Require a pull request before merging
- Require status checks to pass before merging, and select both `test` checks
- Require branches to be up to date before merging

Anyone changing code on a branch opens a pull request; if a test fails, the merge button stays disabled until it is fixed.

## 4. Known limitations

- The tests use fake GraphHopper data. They prove our logic, not that GraphHopper's real API is unchanged. A change on their side would not fail CI.
- The JavaScript front end (`static/js/app.js`) has no automated tests yet.
- There is no deploy step. This is continuous *integration* only.
- There is no code-style or lint check yet.

## 5. Team roles

Roles come from the README team list and the git history. **Please correct anything that is wrong before submitting.**

| Member | Evidence in the repository |
|---|---|
| Kobe Marinduque (derpytadpole, repo owner) | Repository owner; commits on the web front end |
| Yuji Tashiro (yujitashiro00) | Contributor in the repository |
| Julien Novilla | Listed as a team member in the README |
| Yao Acidre | Listed as a team member in the README |

The git history shows branches `feature/api`, `feature/data` and `feature/web`, which suggests the work was split into the API module (`routing_api.py`), the place data (`food_places.py`, `scan_places.py`) and the web page (`templates/`, `static/`). Fill in who took which part.

**What changed for this activity:** everyone needs a basic understanding of GitHub Actions and of writing a pytest test; whoever changes a module also adds or updates its tests.

## 6. Team strategy

- One branch per change (as before: `feature/...`), then a pull request into `main`.
- The pipeline runs on the pull request. If it is red, the author fixes it; nobody merges around it.
- A teammate still reads the diff, but reviews design and logic instead of hunting for regressions.
- A new feature or bug fix comes with a test that would fail without it.
