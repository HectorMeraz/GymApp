/* Firebase web app settings: Firebase console > Project settings > Your apps > Web app.
   These values only identify the project; they are not secrets. Who can read and
   write what is enforced by firestore.rules. Until apiKey is filled in, the app
   runs in local mode (data kept only in the browser). */
window.GYM_FB = {
  apiKey: '',
  authDomain: '',
  projectId: '',
  appId: '',
  // the username typed at sign-in becomes <username>@<userDomain> in Firebase Auth
  userDomain: 'gymapp.example.com'
};
