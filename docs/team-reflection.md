# Team activities and reflection

> Draft written from the repository and from building the pipeline. **Each member should read it and change anything that does not match their own experience before submitting.**

## What did you enjoy about working as a team? What worked well?
- Splitting the work into branches (`feature/api`, `feature/data`, `feature/web`) let people work in parallel; the history shows each branch merged back into `main`.
- The code is split into clear modules (`routing_api.py`, `food_places.py`, `app.py`), so one person's change rarely touched another's files.
- The pipeline gave everyone the same definition of "working": the check is green or it is not.

## What team problems did you encounter and how did you resolve them?
- **Several people changing the same project.** Merging branches into `main` by hand risks breaking it. Pull requests plus a required passing check make every merge go through the same test.
- **Review load.** Reading each diff for mistakes is slow. With the pipeline, reviewers can focus on design and logic.
- **Fill in:** any disagreement or scheduling problem your team actually had.

## What technical problems did you encounter and how did you resolve them?
- **Testing code that depends on a paid, keyed API.** We could not have CI call GraphHopper: it needs a secret key and uses free credits. Fix: tests replace the HTTP call with fake responses (`tests/conftest.py`), so the pipeline needs no secrets.
- **Cached functions leaking between tests.** `routing_api` caches routes with `lru_cache`, so one test could affect the next. Fix: a fixture clears the caches before every test.
- **One route type failing.** In the compare feature a missing bike path should not hide the walk and drive times. Fix: each option reports its own `error`, and the whole request fails only if all three fail.
- **Choosing the tool.** We compared Jenkins, CircleCI and GitHub Actions and chose Actions because it needs no server.
- **Fill in:** any other problem you ran into.

## How was each member held accountable individually and for the team as a whole?
- Individually: every change is a commit or pull request under the author's name, and the author fixes their own red pipeline.
- As a team: `main` only accepts changes with a green pipeline.
- A new feature needs a test that proves it.

## What was your team's decision-making process?
- Discuss, choose the simplest option that meets the requirement, and write the reason down (see the tool comparison in the report). When we disagree, we pick the option that is easier to undo.
- **Fill in:** how your team actually decided (vote, owner of the module decides, etc.).

## Overall, how were the team dynamics and what were any lessons learned?
- **Fill in:** your own view of the dynamics.
- Lessons:
  1. Automate the checks you keep doing by hand.
  2. Fake the outside services in tests so they are fast, free and repeatable.
  3. Start the pipeline small and add steps (lint, deploy) once it is stable.
  4. Write the test together with the feature.
