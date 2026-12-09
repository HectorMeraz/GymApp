# Mi Rutina

Personal fitness and nutrition web app for the phone (UI in Spanish): daily routine
with sets, reps and loads, meal tracking against a nutrition plan, watch activities,
progress calendar, body measurements and profile goals.

## Layout

```
docs/                    the site (no build step; GitHub Pages serves this folder)
  index.html             the whole app: HTML, CSS and JavaScript
  firebase-config.js     Firebase web app settings (public identifiers, not secrets)
  vendor/                Firebase JS SDK 13.4.0 compat builds (Apache-2.0)
firestore.rules          who can read and write what in Firestore
firebase.json            rules file and local emulator ports
vercel.json              serves docs/ on Vercel (alternative host)
```

## Where it runs

`index.html` picks its storage at start:

1. **Inside Claude** (`window.claude` exists): the Claude artifact runtime, with
   `db` (cloud storage under `data/users/<id>`), `user` and `sample` (Claude
   estimates for meals, watch screenshots and nutrition labels).
2. **On the web** (`firebase-config.js` has an `apiKey`): a sign-in screen, then
   Firebase Auth and Firestore. Each account keeps its documents under
   `users/<uid>/docs/<id>`. The username typed at sign-in becomes
   `<username>@<userDomain>` (`gymapp.example.com`, a reserved domain that never
   receives mail). There is no sign-up screen: accounts are created in the
   Firebase console, and `firestore.rules` only lets the listed emails in.
   The Claude features hide themselves on the web.
3. **Otherwise**: `localStorage` in the browser (keys prefixed with `mirutina:`).

## Data documents

Every record is one JSON document whose id says what it is:

- `plan`: weekly routine, meal plan, chosen template
- `profile`: personal data and goals
- `log-YYYY-MM-DD`: one day (sets, meals, swaps)
- `meas-YYYY-MM-DD`: weight and body composition
- `body-YYYY-MM-DD`: circumferences (cm) and skinfolds (mm)
- `wk-YYYY-MM-DD-HHMM`: watch activity
- `foods`: the user's own products

Keep these ids and fields compatible so saved data keeps loading. Firestore does not
accept arrays nested directly in arrays, so keep lists as arrays of objects.

## Web setup

1. **Firebase** (free Spark plan): create a project, enable Authentication with
   Email/Password, add the users, create a Firestore database in production mode
   and paste `firestore.rules` into its Rules tab. Register a Web app and copy its
   `apiKey`, `authDomain`, `projectId` and `appId` into `docs/firebase-config.js`.
2. **GitHub Pages**: Settings > Pages > Deploy from a branch > `main`, folder
   `/docs`. Every push to `main` publishes at `https://hectormeraz.github.io/GymApp/`.
   (Vercel also works: `vercel.json` serves `docs/`.)

To add a user later: create it in Firebase Authentication as
`<username>@gymapp.example.com` and add that email to the list in `firestore.rules`.

## Local testing

```sh
npx firebase-tools emulators:start --project demo-gymapp --only auth,firestore
python3 -m http.server 5173 --directory docs
```

For the emulators, serve a `firebase-config.js` with `emulator: true` and the
`demo-gymapp` project id.
