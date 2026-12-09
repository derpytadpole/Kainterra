# Kainterra: video presentation script (about 6 to 8 minutes)

Record as a screen capture with voiceover. Each section lists what to show.

## 1. Intro (30 s)
- Say: Kainterra is the UST Food Trip Navigator. A Flask app that uses the GraphHopper API for directions and search.
- Show: the running app (`python app.py`, http://127.0.0.1:5000) and the repository folders.

## 2. The problem (30 s)
- Say: four of us push to one repo; manual review misses breaks; we find them only when the app runs.

## 3. Application code with new features (1.5 min)
- Show `compare_routes()` and `get_crawl()` in `routing_api.py`.
- Show `/api/compare` and `/api/crawl` and the shared `trip_points()` helper in `app.py`.
- Say what each does, using the objectives in `docs/ci-cd-project-report.md`.
- Optional: show a request in a REST client or `curl` with your own GraphHopper key.

## 4. Changes pushed to GitHub (45 s)
- Show the branch `feature/ci-tests`, its commits and pull request #4, which was merged into `main` after all four checks passed.

## 5. Test cases (1.5 min)
- Open `tests/test_routing_api.py` and `tests/test_api.py`.
- Walk through three tests: `test_compare_routes_survives_one_profile_failing`, `test_crawl_rejects_bad_requests` (includes duplicate stops), and `test_get_route_is_cached_so_changing_units_costs_no_extra_call`.
- Explain the fake GraphHopper in `tests/conftest.py`: no key, no network.
- In a terminal run `python -m pytest` and show 68 passing tests.

## 6. CI/CD pipeline (1.5 min)
- Open `.github/workflows/ci.yml`: triggers, the Python 3.11 and 3.12 matrix, the steps.
- Open the Actions tab and show a green run.
- **Show the safety net:** on a new throwaway branch from `main` (pull request #4 is already merged) break something (for example change `"foot"` to `"walk"` in `PROFILES`), push, open a PR, show the red check, then fix it and show it turn green.
- Mention Jenkins and CircleCI were considered and why Actions was chosen.

## 7. Reflection (1 min)
Use the points in `docs/team-reflection.md`: what went wrong, how you found the fix, what you learned.

## 8. Close (15 s)
- Next steps: build the page UI for compare and crawl, add front-end tests, add a lint step.
