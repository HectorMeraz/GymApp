# Mi Rutina

Personal fitness and nutrition web app for the phone (UI in Spanish): daily routine
with sets, reps and loads, meal tracking against a nutrition plan, watch activities,
progress calendar, body measurements and profile goals.

## Layout

```
docs/                    the site (no build step)
  index.html             the whole app: HTML, CSS and JavaScript
  supabase-config.js     Supabase project URL and publishable key (public identifiers, not secrets)
  apple-touch-icon.png   home-screen icon for iPhone (180 px)
  icon-192.png, icon-512.png, manifest.webmanifest
                         icon and name when the site is installed on a phone
  .nojekyll              lets GitHub Pages serve the files as they are
supabase/schema.sql      the docs table and who can read and write what
vercel.json              serves docs/ on Vercel
tools/make_icon.py       redraws the icons: python tools/make_icon.py docs
```

## Where it runs

`index.html` picks its storage at start:

1. **Inside Claude** (`window.claude` exists): the Claude artifact runtime, with
   `db` (cloud storage under `data/users/<id>`), `user` and `sample` (Claude
   estimates for meals, watch screenshots and nutrition labels).
2. **On the web** (`supabase-config.js` has a `url` and `key`): a sign-in screen, then
   Supabase Auth and one Postgres table, `public.docs`, with one row per document
   (`user_id`, `id`, `data` as JSON). Row Level Security lets each account read and
   write only its own rows, and only the emails listed in `public.is_member()`.
   The app talks to Supabase's REST API with plain `fetch` (no SDK) and saves each change
   as an upsert. To spare mobile data it keeps a copy of the documents in `localStorage`
   (`mirutina.c1.<user id>.<doc id>`, with each row's `updated_at`): at start and when
   the app comes back to the screen (at most every 20 s) it asks for the newest row and
   the row count, and only if those differ (or an hour has passed) it reads the list of
   ids and times and downloads just the documents that changed. Signing out deletes the
   copy. Saves wait 450 ms after the last keystroke (1.5 s for `plan` and `foods`) and are
   sent at once when the app leaves the screen. Name, date of birth, weight and height are
   required: while an account lacks any of them, the app opens on a form that asks for
   them and cannot be closed, only filled in or left by signing out. It also asks, as
   optional, for % fat and % muscle; weight, fat and muscle are saved as today's `meas-`
   document. An account that had none of its personal data goes on to Perfil after it.
   On the web the page does not zoom (pinch or double tap).
   The username typed at sign-in
   becomes `<username>@<userDomain>` (`gymapp.example.com`, a reserved domain that never
   receives mail). There is no sign-up screen, and sign-ups are turned off in Supabase:
   accounts are created in the dashboard. The Claude features hide themselves on the web.
3. **Otherwise**: `localStorage` in the browser (keys prefixed with `mirutina:`).

## Data documents

Every record is one JSON document whose id says what it is:

- `plan`: weekly routine, the meals of the diet in use, chosen template. Without one, the app
  suggests a normal 5-day gym split (`gym-5d-1`) and a balanced 2,000 kcal menu
  (`balanced-2000`); exercises start with no weight until one is logged. `menu` is the
  suggested diet the meals started from, `diet` the id of the diet in use in `diets`, `d0` the
  first diet kept (days logged before there were several diets belong to it) and `dpick` that
  the user chose a diet or dismissed the prompt in Hoy
- `diets`: the user's diets (`items: [{id, name, menu, meals, at}]`). Suggested diets:
  `balanced-2000` (2,000 kcal), `light-1600` (bajar de peso), `gain-2600` (ganar músculo) and
  `veg-1900` (vegetariana); each has meals `m1`..`m5` with equivalents and several dishes.
  Picking another diet first copies `plan.meals` into the entry of the diet in use, so each
  diet keeps its own changes
- `profile`: personal data and goals; `birth` (YYYY-MM-DD) gives the age, and `age` is kept
  in step with it for profiles saved before the date of birth existed
- `log-YYYY-MM-DD`: one day (sets, meals, swaps); `dt` is the diet in use that day, so an
  earlier day keeps showing its own meals and kcal after a change of diet
- `meas-YYYY-MM-DD`: weight and body composition
- `body-YYYY-MM-DD`: circumferences (cm) and skinfolds (mm)
- `wk-YYYY-MM-DD-HHMM`: watch activity
- `foods`: the user's own products

Keep these ids and fields compatible so saved data keeps loading. Keep lists as arrays
of objects, never arrays nested directly in arrays: that is the shape the data has always
had, and Firestore-style stores refuse nested arrays.

## Web setup

1. **Supabase** (free plan; a project with no activity for 7 days is paused and is
   restored from the dashboard):
   - Create a project. In SQL Editor, run `supabase/schema.sql`.
   - Authentication > Sign In / Providers: turn off "Allow new users to sign up".
   - Authentication > Users > Add user > Create new user, with "Auto Confirm User".
   - Project Settings > API Keys: copy the project URL and the publishable key into
     `docs/supabase-config.js`.
2. **Vercel** (free Hobby plan): import this repository. `vercel.json` serves
   `docs/`; every push to `main` deploys.
   GitHub Pages also works (Settings > Pages > Deploy from a branch > `main`, folder
   `/docs`), but for a private repository it needs a paid GitHub plan.

To add a user later: create it in Supabase Authentication as
`<username>@gymapp.example.com`, add that email to `public.is_member()` in
`supabase/schema.sql` and run the file again in SQL Editor.

## Local testing

```sh
python3 -m http.server 5173 --directory docs
```

With the real `supabase-config.js` this signs in against the real project. Without a
`url` and `key` the app runs in local mode.
