# Fix Mapbox Secret Push Block - TODO
Status: [IN PROGRESS]

## Approved Plan Steps:

1. [ ] **Create .env.example** in the-hive/ with MAPBOX_TOKEN placeholder
2. [ ] **Create .env.local** in the-hive/ (gitignored, user will add real token)
3. [ ] **Edit the-hive/src/app/page.tsx** - Replace hardcoded token with process.env.NEXT_PUBLIC_MAPBOX_TOKEN
4. [ ] **Verify no other secrets** (search_files again post-edit)
5. [ ] **Execute git rebase** to amend commit c27f5cbcbb59590bf834251b56cd630ba87c6eeb
6. [ ] **Test Next.js dev server** in the-hive/
7. [ ] **Force push** to origin main
8. [ ] **attempt_completion** with success & run command

Next step: Create .env files

