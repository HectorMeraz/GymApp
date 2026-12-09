/* Supabase settings: Supabase dashboard > Project Settings > API (or the Connect button).
   url and key (the publishable key, or the legacy anon key) only identify the project;
   they are not secrets. Who can read and write what is enforced by supabase/schema.sql.
   Until url and key are filled in, the app runs in local mode (data kept only in the browser). */
window.GYM_SB = {
  url: 'https://gvdcrsomynlxjbiruxuc.supabase.co',
  key: 'sb_publishable_QxKgiA9Crnm9z6QY2RRueg_xnH4PweS',
  // the username typed at sign-in becomes <username>@<userDomain> in Supabase Auth
  userDomain: 'gymapp.example.com'
};
