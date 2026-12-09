# Mi Rutina

Personal fitness and nutrition web app for the phone (UI in Spanish): daily routine
with sets, reps and loads, meal tracking against a nutrition plan, watch activities,
progress calendar, body measurements and profile goals.

## How it runs today

The whole app is a single file, `index.html` (HTML, CSS and JavaScript, no build step).
It is published as a Claude artifact and uses the artifact runtime through
`window.claude.use(...)`:

| Capability | Used for |
| --- | --- |
| `db` | Cloud storage per user, under `data/users/<id>` |
| `user` | The signed-in viewer's id |
| `sample` | Claude estimates: meals from a description or photo, watch screenshots, nutrition labels |

When the page is opened outside Claude, `window.claude` is missing and the app falls
back to `localStorage` (keys prefixed with `mirutina:`). The Claude features hide
themselves in that mode.

## Data documents

Every record is one JSON document whose id says what it is:

- `plan`: weekly routine, meal plan, chosen template
- `profile`: personal data and goals
- `log-YYYY-MM-DD`: one day (sets, meals, swaps)
- `meas-YYYY-MM-DD`: weight and body composition
- `body-YYYY-MM-DD`: circumferences (cm) and skinfolds (mm)
- `wk-YYYY-MM-DD-HHMM`: watch activity
- `foods`: the user's own products

Keep these ids and fields compatible so saved data keeps loading.

## Run locally

Open `index.html` in a browser, or serve the folder:

```sh
python3 -m http.server 8000
```

## Roadmap

Web version with accounts: Firebase Hosting, Firebase Auth (email and password) and
Firestore, with per-user security rules. The `db` calls already follow Firestore's
shape (`collection`, `doc().set()`, `where().limit().onSnapshot()`).
