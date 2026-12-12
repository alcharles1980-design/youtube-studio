# Playbook: full sweep (AQA-style single-file apps)

1. Bump the version number. **Never skip this.**
2. Rename `app_vN.jsx` → `app_vN+1.jsx`. Update `build.js` and the `package.json` version.
3. Build.
4. Verify that the routes match the menu items.
5. Check for duplicate Supabase methods.
6. Confirm there are zero undocumented features (CollapseStage docs updated).
7. **verifier**: trace one value end to end on a changed feature.
8. Push to a branch with a comprehensive commit message. Pushing to main or deploying needs Albert's OK.
