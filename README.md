# Low DRR Dashboard
1. Repo → Settings → Secrets → Actions → add `ZIP_PASSWORD` (zip password).
2. Settings → Pages → Source: **GitHub Actions**.
3. Commit a new `data/Low_DRR_YYYYMMDD.zip` to `main` → dashboard rebuilds (newest date in filename wins).
Local: `ZIP_PASSWORD=... python3 scripts/build.py && python3 -m http.server -d site`
