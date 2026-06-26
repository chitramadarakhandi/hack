# Malware Whisperer Brain

Last updated: 2026-06-26

Read this file first when an AI model or developer enters this repo. It is a
compact context map for the current product, the user's priorities, and the
sandbox work that was recently fixed. If this file conflicts with live code,
trust the code after inspecting it.

## Mission

Malware Whisperer is a CID hackathon malware-analysis workspace. The goal is a
working local product that can accept Android APKs and related artifacts, run
static analysis, run dynamic sandbox analysis, preserve evidence, and produce
usable analyst-facing results.

The repo is a monorepo:

- `malware-whisperer-backend`: FastAPI backend, SQLite/cache state, sandbox
  orchestration, static analysis, decompilation, reports, tests.
- `malware-whisperer-frontend`: React/Vite frontend, analysis UI, sandbox panel,
  API client/types.

The user's standing priority is: get the real product working first. Avoid
turning failures into fake success, demo mode, or login friction.

## User Directives

- Full working project first. Polish and access control come later.
- Auth is last. Current local mode is intended to be open with
  `DISABLE_AUTH=true`; do not add a login screen unless explicitly asked.
- Do not use fake/demo sandbox results as a substitute for live execution.
- When sandbox fails, preserve the exact install/runtime error and explain it.
- Inspect `git status --short` before edits. The worktree is often dirty.
- Do not revert changes you did not make.
- Keep reporting/output generation in scope.
- Prefer concrete verification over broad success claims.

## Current Local Run State

As of this update, the working local setup is:

- Backend: `http://127.0.0.1:8001`
- Frontend: `http://localhost:5173`
- Frontend env: `malware-whisperer-frontend/.env.local` points
  `VITE_API_BASE=http://127.0.0.1:8001`
- Backend env: `SANDBOX_PROVIDER=auto`

Port `8000` previously had a stale Windows listener owned by PID `24220`, so
the backend was moved to port `8001`. Do not assume `8000` is usable until that
listener is gone.

Useful commands:

```powershell
cd "C:\Users\Rohan Ambathi\Downloads\cid hackthon\malware-whisperer-backend"
venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8001
```

```powershell
cd "C:\Users\Rohan Ambathi\Downloads\cid hackthon\malware-whisperer-frontend"
npm run dev -- --host 0.0.0.0
```

Backend `run.bat` may still target port `8000`; use the explicit uvicorn command
above while `8000` is blocked.

## Architecture Map

Backend files to inspect first:

- `app/main.py`: FastAPI app and routes for upload, analysis, sandbox,
  decompile/report flows.
- `app/analysis.py`: static APK/artifact analysis.
- `app/sandbox.py`: sandbox provider selection, `auto` provider, local ADB
  provider, emulator wrapper.
- `app/sandbox_orchestrator.py`: disposable Android emulator boot, install,
  execution, logcat, Frida, artifacts, status.
- `app/apk_package.py`: APK/split-bundle extraction, ABI detection, install
  planning, split metadata.
- `app/jadx_decompiler.py`: JADX decompilation integration.
- `app/reports.py`: report/PDF generation.
- `app/db.py`: SQLite/state layer.
- `setup_sandbox.ps1`: Windows setup for Android SDK/emulator, Frida, JADX.

Frontend files to inspect first:

- `src/lib/api.ts`: API base URL, request helpers, sandbox response types.
- `src/components/analysis/DynamicSandboxPanel.tsx`: analyst-facing sandbox
  status/run UI and install/router details.

## Important Routes

- `GET /api/sandbox/status`: readiness gate. Check provider, ready flag, ADB,
  emulator, Frida, JADX, AVD, watchdog, and environment details here first.
- `POST /api/sandbox/run/{sha256}`: dynamic sandbox run for a retained upload.
- Upload/analysis routes live in `app/main.py`; inspect current code before
  changing assumptions.

## Current Sandbox Behavior

`SANDBOX_PROVIDER=auto` is the intended local default now.

The sandbox accepts:

- `.apk`
- `.xapk`
- `.apks`
- `.apkm`

Bundle/split handling now preserves split APKs under uploads and can install
them with `adb install-multiple`. Install planning includes:

- package metadata
- native ABIs
- split ABIs
- device ABIs
- compatible and skipped splits
- router/provider choice
- exact install command strategy

Provider routing expectation:

- Use emulator when the package is compatible with the emulator.
- Use a local ADB device when needed and available.
- Keep emulator as fallback when no local device exists, because some emulator
  images expose ARM ABIs through native bridge after boot.

The goal is to make as many APKs work as possible, not to pretend every APK can
run in every environment. A failure may be valid and should be reported exactly.

## Known Sandbox Failure Categories

Do not call these generic "sandbox broken" without evidence:

- Missing full split bundle. A single base APK may not be installable alone.
- `INSTALL_FAILED_NO_MATCHING_ABIS`: package native libraries do not match the
  runtime device/emulator ABI.
- `INSTALL_FAILED_MISSING_SHARED_LIBRARY`: package requires a system library
  such as `com.google.android.trichromelibrary`, Play Services, or a vendor
  component not present on the image.
- SDK/API mismatch between package requirements and emulator/device.
- Anti-emulator behavior, root/debug checks, or Frida detection.
- App requires account login, real network, Google services, push services, or
  device-specific features.
- Retained uploaded file is missing from storage/cache.
- Timeout while booting emulator, installing, launching, or collecting evidence.

When triaging, preserve exact strings such as
`INSTALL_FAILED_NO_MATCHING_ABIS`,
`INSTALL_FAILED_MISSING_SHARED_LIBRARY`, or split-package errors.

## Verified Sandbox Evidence

Recent live verification before this file was created:

- Aurora sample, SHA prefix `f30ee9e`, sandbox run id `52`, emulator provider,
  success in about 72 seconds.
- TapTap ARM-only sample, SHA prefix `8a85129`, sandbox run id `54`, emulator
  provider, success in about 81 seconds.

The TapTap run matters because it previously exposed the ABI/split-routing gap.
The install plan showed APK ABIs `arm64-v8a`, `armeabi-v7a`; the runtime device
reported `x86_64`, `x86`, `arm64-v8a`, `armeabi-v7a`, `armeabi`.

## Verification Commands

Backend full suite:

```powershell
cd "C:\Users\Rohan Ambathi\Downloads\cid hackthon\malware-whisperer-backend"
venv\Scripts\python.exe -m pytest -q
```

Recent full backend result: `161 passed, 1 warning`.

Backend sandbox/API focused suite:

```powershell
venv\Scripts\python.exe -m pytest tests/test_apk_package.py tests/test_sandbox_orchestrator.py tests/test_api.py -q
```

Recent focused backend result: `36 passed, 1 warning`.

Frontend sandbox component test:

```powershell
cd "C:\Users\Rohan Ambathi\Downloads\cid hackthon\malware-whisperer-frontend"
npx vitest run src/__tests__/components/DynamicSandboxPanel.test.tsx
```

Recent frontend component result: `1 passed`.

Frontend production build:

```powershell
npm run build
```

Recent build passed. Vite may warn that some chunks are larger than 500 kB.

## Before Editing

Always start with:

```powershell
git status --short
```

For sandbox bugs, also do:

```powershell
Invoke-RestMethod http://127.0.0.1:8001/api/sandbox/status
```

Then inspect:

- latest `sandbox_runs`
- retained upload for the target SHA
- exact ADB install output
- provider selected by `SANDBOX_PROVIDER`
- emulator/device ABI list
- whether the input was a single APK or split bundle

Do not delete retained uploads, reports, or cache state unless the user asks.

## Current Dirty Worktree Snapshot

As of this file's creation, these changes were already present and should be
treated as intentional in-progress work:

- `malware-whisperer-backend/.env.example`
- `malware-whisperer-backend/README.md`
- `malware-whisperer-backend/app/main.py`
- `malware-whisperer-backend/app/sandbox.py`
- `malware-whisperer-backend/app/sandbox_orchestrator.py`
- `malware-whisperer-backend/setup_sandbox.ps1`
- `malware-whisperer-frontend/src/components/analysis/DynamicSandboxPanel.tsx`
- `malware-whisperer-frontend/src/lib/api.ts`
- `malware-whisperer-backend/app/apk_package.py`
- `malware-whisperer-backend/tests/test_apk_package.py`

Runtime/cache sidecars may also appear while the backend is running:

- `malware-whisperer-backend/.cache/cache.db-shm`
- `malware-whisperer-backend/.cache/cache.db-wal`
- `malware-whisperer-backend/.cache/9b/`

Do not assume cache sidecars are source edits.

## Recent Implementation Thread

The recent sandbox repair added or changed:

- split-bundle retention for `.xapk`, `.apks`, and `.apkm`
- ABI extraction and compatibility planning
- `adb install-multiple` support for split APK sets
- `SANDBOX_PROVIDER=auto`
- emulator/runtime ABI-aware planning
- frontend install/router details in the sandbox panel
- API types for the richer sandbox status/run payloads
- backend docs/config for sandbox provider selection

The point of those changes is to make "every APK should work" mean "route and
explain every APK intelligently": run it when the available device/emulator can,
and when it cannot run, return the real technical reason.

## Future Work

Likely useful next steps:

- Attach a sacrificial ARM64 physical Android device for wider APK coverage.
- Add or document a Google APIs / Play Services emulator image for GMS-dependent
  apps.
- Improve full bundle handling if `.aab` or more exotic split formats are
  needed.
- Clean up the stale port `8000` listener outside the app if it persists.
- Add more sandbox regression tests for split selection and install-error
  reporting.

## Working Style for Future AI

Be practical. Read this file, inspect the live code and git state, then move.
When answering the user, say exactly what works, what failed, and what command
or file proves it. The user is trying to ship a working analysis system, not a
pretty demo.
