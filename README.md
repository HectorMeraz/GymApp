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
  productos-mx.json      about 300 common branded products in Mexico (made by tools/make_catalog.py)
  vendor/zxing/          barcode reader for phones without their own (zxing-wasm 3.1.9, MIT)
  .nojekyll              lets GitHub Pages serve the files as they are
supabase/schema.sql      the docs table and who can read and write what
vercel.json              serves docs/ on Vercel
tools/make_icon.py       redraws the icons: python tools/make_icon.py docs
tools/catalog.txt        which products are in the catalogue, with their portion and food group
tools/make_catalog.py    builds docs/productos-mx.json from that list: python tools/make_catalog.py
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
- `diets`: the user's diets (`items: [{id, name, menu, meals, goal, at}]`). The balanced menu
  (`balanced-2000`) is the only built-in diet and what a new account starts with; any other is
  created in the app with a name, an optional kcal goal (`goal`; `plan.kgoal` for the diet in
  use; Hoy measures the day against it, or without one against what the meals add up to) and either the balanced meals or 5 empty meals. Picking another diet first copies
  `plan.meals` into the entry of the diet in use, so each diet keeps its changes.
  A dish (an entry of a meal's `opts`) can be built from foods: `items`, the same shape as the
  foods of `log.mf`, with `pid` for the user's products, whose kcal are read live from `foods`
  so correcting a label updates every dish that uses it. A meal's planned kcal is its `kc` when
  set, otherwise its equivalents (`eq`), otherwise the average of its dishes built from foods.
  Protein, carbohydrates and fat are computed, not stored: catalog foods from a table in the code
  (`FMAC`, per main unit), products from their label (or, without it, from their kcal and type),
  Claude's estimates from their equivalents scaled to their kcal, and a meal without foods from its
  `eq` with the macronutrients of the Mexican equivalents system
- `log-YYYY-MM-DD`: one day (sets, meals, swaps); `xt` is a list of extra exercises done only that
  day (same shape as those of `plan`, their sets in `ex` by id), which leave the weekly plan as it
  is and count in the calendar once done, never as missed; `dt` is the diet in use that day, so an
  earlier day keeps showing its own meals and kcal after a change of diet; `wa` the glasses of
  water (250 ml) drunk that day, against `profile.water` or, without it, 35 ml per kg of the last
  weight. The weight suggested for a set comes from the last earlier day the same
  exercise (by name) has sets done with weight: its top weight plus 5 lb (10 lb on bar, plates or
  machine for squat, hip hinge and glute) when every planned set reached the planned reps there,
  otherwise the same weight. In `mf`, what was eaten instead of the menu, a food of the product
  catalogue keeps its grams per unit in `m: {p, c, f}` (protein, carbohydrates, fat)
- `meas-YYYY-MM-DD`: weight and body composition
- `body-YYYY-MM-DD`: circumferences (cm) and skinfolds (mm)
- `wk-YYYY-MM-DD-HHMM`: watch activity
- `foods`: the user's own products, with their figures per portion. `ean` is the barcode and
  `src` is `off` when the data came from Open Food Facts; both are optional
- `shop`: the grocery list (`days`: 3, 7 or 14; `got`: the keys ticked as bought; `extra`: items
  added by hand). The list itself is computed from the diet in use: from today, for each day, the
  dish each meal shows that day (the one picked or the daily rotation) and its portion; dishes
  built from foods add their foods, and dishes written as text add the ingredients written with
  an amount

Keep these ids and fields compatible so saved data keeps loading. Keep lists as arrays
of objects, never arrays nested directly in arrays: that is the shape the data has always
had, and Firestore-style stores refuse nested arrays.

## Branded products

A product can be added to a meal, or saved in `foods`, from three places, in this order:

1. The user's own products (`foods`).
2. The catalogue, `productos-mx.json` (35 KB), downloaded the first time a sheet needs it.
   Its products can be logged without saving them first. Saving a dish of the diet copies the
   ones it uses to `foods` (id `mx-<barcode>`), because dishes read their products from there.
3. Open Food Facts, only when the user taps "Buscar en internet" or looks up a barcode that
   the first two do not have. The app sends just the text or the number, without cookies or
   referrer. These products always go through the form, to be checked against the label.

Barcodes are read with the phone's own reader (`BarcodeDetector`, Chrome on Android) or with
ZXing (iPhone and others), about 1 MB that is downloaded only then. The number can also be
typed. The camera needs HTTPS or `localhost`. Inside Claude the page cannot reach other sites,
so there are no catalogue or internet results there.

To change the catalogue, edit `tools/catalog.txt` and run `python tools/make_catalog.py`. It
takes the figures per 100 g or ml from Open Food Facts by barcode, and leaves out and lists the
products whose figures are missing or do not add up. Running it again refreshes the figures.

The data comes from [Open Food Facts](https://world.openfoodfacts.org) contributors under the
[Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). `productos-mx.json`
stays under that license, and the app has to keep showing the credit next to the results.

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
