# Project Binder

This document tracks all standards, workflows, and decisions for WiFi Toolkit Pro.

## Purpose
To consolidate WiFi tools into a modular, user-centric application.

## Standards
- Naming: lowercase, underscores
- Logging: NDJSON + readable mirrors
- Modes: simulate, dry-run, live
- Exports: CSV, JSON, TXT, M3U/M3U8

## Workflow
1. Select mode
2. Run diagnostics
3. Tune settings
4. Export results
5. Review logs


Got you, Andrew. I reviewed what I can access from the two repos and your binder-style docs, then pulled it together into one clean, future-proof plan.

* **`trailer_wifi_tuning`** exists and currently contains a `scripts/` folder and a file listing—looks like a PowerShell-first repo that you started for the trailer-park use case. ([GitHub][1])
* The **`wifi_toolkit` “settings”** URL requires you to be signed in (it’s a repo settings page), so I can’t view it directly. Functionally, though, your intent is clear: you want a universal GUI toolkit with a launcher and a `.bat` entry point.
* Your binder “docs” convention (index, standards, etc.) is visible in the separate project and is a good model to reuse for this tool. ([GitHub][2])

Below is a consolidated design that merges both Wi-Fi repos into a **single, modular, GUI-first toolkit**—and keeps your “simulate / dry-run / live” operating modes, logging standards, and binder docs.

---

# One Toolkit to Rule Them All

## Name & Repo Layout

Propose **`wifi_toolkit`** (keep the name) with this top-level structure:

```
wifi_toolkit/
  app/
    ui/                     # PyQt5 .py (Qt Designer .ui optional)
    core/                   # engines, workers, models
    plugins/                # optional extensions
    resources/              # icons, svg, help images
  cli/
    wifi_tool.py            # CLI entry (mirrors GUI features)
  bin/
    launcher.bat
    launcher.ps1
  configs/
    profiles/               # e.g., home.yaml, trailer.yaml, field.yaml
    defaults.yaml
  docs/
    index.md                # binder-style doc index (TOC + versions)
    standards.md            # naming/logging/modes etc.
    how_to/
      quickstart.md
      troubleshooting.md
      field_checklist.md
  logs/
    app/                    # human-readable logs
    etl/                    # NDJSON event logs
    web/                    # (if any remote calls)
  data/
    staging/
    exports/
  tests/
  pyproject.toml            # build + deps
  README.md
  LICENSE
```

### Keep your standards (expanded)

* **Naming**: lowercase, underscores, no spaces *(keep)*
* **Modes** *(keep; harmonized)*:

  * `simulate` – fixtures only, UI fully interactive, no device I/O
  * `dry_run` – scan & probe hardware, write to `data/staging`, generate diffs & reports, **no config commits**
  * `live` – perform changes, write final exports, persist profiles, **always confirm**
* **Logging** *(expanded)*:

  * **NDJSON** (machine): `logs/etl/*.ndjson` with `ts, level, event, attrs{…}, trace_id, run_id, profile`
  * **Readable** (human): `logs/app/YYYY-MM-DD_app.log` (no duplicate timestamps in every row; clean summaries)
  * **Sampling**: DEBUG sampled in simulate/dry\_run; full DEBUG per module toggleable from UI
  * **Privacy**: redact tokens/passwords (masking policy in `standards.md`)
* **Exports** *(generic framework)*: CSV, JSON, TXT (*and—for IPTV-adjacent projects—M3U/M3U8 support stays available via plugin; doesn’t pollute the core Wi-Fi tool*)

---

## Core Capabilities (modules)

1. **Discovery & Survey**

   * Scan radios, enumerate SSIDs (2.4/5/6 GHz), channels, widths, security, BSSID, RSSI, noise floor
   * Local device inventory (adapters, drivers, capabilities)
   * Save raw survey snapshots (JSON) + pretty summary (CSV/HTML)

2. **Site Profiles & Playbooks**

   * Profile per location (e.g., `home`, `trailer`) with *target SSIDs, channel plan constraints (Canada), DFS policy, legacy device allowances, band-steering rules, hide-SSID intent, roaming aggressiveness guidance*
   * Playbooks = ordered steps for each profile (used by the guided UI)

3. **Health & Troubleshooting**

   * Connectivity tests (ping/DNS/HTTP), AP association logs, DHCP timings
   * Sticky-client/roaming checks, band steering & RSSI thresholds
   * Channel conflict detection (overlap, co-/adjacent interference)

4. **Optimization**

   * Suggest channel/width per band (respect **ISED/Canada** limits)
   * Guest vs IoT SSID isolation templates
   * Beacon & DTIM timing presets; minimum data rate policy presets
   * UniFi-focused helpers (read/export current config; **no credentials stored in logs**)

5. **Apply (Config)**

   * `simulate`: preview diffs only
   * `dry_run`: reach devices, test commands, no commit
   * `live`: commit changes with checkpoint & rollback artifact
   * Before/after snapshots + rollback scripts in `data/exports/rollbacks/`

6. **Monitor (Short-term session)**

   * Rolling tests during a time window (e.g., 15–60 min) to catch “SSID drops,” “associated/no internet,” etc.
   * Timeline view + exportable report

7. **Reports**

   * Executive summary (HTML) + technical appendix (CSV/JSON)
   * Attach run metadata (profile, modes, versions)

8. **Plugins (optional)**

   * *IPTV exports* live as a plugin to keep the Wi-Fi core clean.
   * Room to add “device vendor helpers” (TP-Link CPE, UniFi, Asuswrt-Merlin) as separate plugin folders.

---

## GUI: User-Centric, Guided Flow (PyQt5)

### Global UI elements

* Top menu: **File | Run | View | Tools | Help**

  * *File*: Profiles (new/edit/duplicate), Import/Export config, Open logs folder
  * *Run*: Simulate / Dry-Run / Live toggle; “Start Guided Run”
  * *View*: Show/hide panels (Log console, Timeline, Diff)
  * *Tools*: Vendor helpers (UniFi snapshot, TP-Link channel check), Driver info
  * *Help*: “User Tips”, “How this toolkit works”, “About”
* Status bar: current **Mode**, **Profile**, **Run ID**, live log tail (INFO only)
* Side rail: stepper with progress & validation states

### Main workflow (visual stepper)

1. **Profile & Mode** → pick `home` / `trailer` (or create new), choose `simulate`/`dry_run`/`live`
2. **Survey** → Start scan → live table (SSIDs, BSSID, band, channel, width, RSSI)
3. **Health** → run quick tests (associate, DHCP, DNS, HTTP), capture failures with hints
4. **Optimize** → tool proposes channel/width & policy changes (**Canada-legal set**), user toggles/edits
5. **Preview** → show **Diff View** with exact changes (human + NDJSON events)
6. **Apply** (`live` only) → commit with rollback point; show post-checks
7. **Monitor** → optional rolling tests; timeline chart + “Save Report”
8. **Report** → open HTML report, link to artifacts & logs

> Each pane logs *every* action/variable to NDJSON (with `event` names like `scan.start`, `scan.result`, `opt.suggestion`, `apply.commit`, etc.) and writes a readable summary line to the app log.

---

## Multithreading & Responsiveness

* Use **`QThreadPool` + `QRunnable`** for scans, health checks, and monitor loops; communicate with signals/slots so the UI never blocks.
* Safe cancellation on long scans; per-task timeouts (configurable in `defaults.yaml`).
* Rate-limit log writes (no UI spam); aggregate low-value debug into NDJSON only.

---

## Central Logging (exact shape)

* **NDJSON event example** (one line):

  ```json
  {"ts":"2025-09-13T14:05:01.225-04:00","level":"INFO","event":"scan.result",
   "run_id":"r-20250913-1403-2fd","profile":"trailer","attrs":{"bssid":"84:xx:…","ssid":"Aintree_5G","band":"5","chan":149,"width":80,"rssi":-62}}
  ```
* **Readable app log**:

  ```
  2025-09-13 14:05:01  INFO  [r-20250913-1403-2fd trailer] Scan: Aintree_5G @ ch 149/80MHz RSSI -62 (OK)
  ```

---

## Config & Profiles

* **`configs/defaults.yaml`**: timeouts, scan depth, legal bands (per region), report options
* **`configs/profiles/trailer.yaml`** (example):

  ```
  region: CA
  target_ssids:
    - name: my.aintree
      band: [2.4, 5]
      hide: false
      min_data_rate: 12
      legacy_2g_iot: true
  uniFi:
    controller_url: https://192.168.2.1
    apply_via: 'ssh'          # or API (future)
  policy:
    dfs_allowed: false
    prefer_non_dfs: true
    channel_widths: {2g: 20, 5g: 40}
  ```
* **Secrets** stored via OS keyring; never written to NDJSON or app logs.

---

## CLI parity

```
wifi_tool.py survey --profile trailer --mode dry_run --out data/staging/survey_$(date).json
wifi_tool.py optimize --profile trailer --suggest --out data/staging/opt.json
wifi_tool.py apply --profile trailer --from data/staging/opt.json --mode live
wifi_tool.py report --run r-20250913-1403-2fd --html data/exports/report.html
```

---

## Launchers (Windows-friendly)

**`bin/launcher.bat`**

```bat
@echo off
setlocal
REM --- Detect venv next to repo ---
set VENV=%~dp0..\venv
if not exist "%VENV%\Scripts\python.exe" (
  echo Creating virtual environment...
  py -3 -m venv "%VENV%"
  "%VENV%\Scripts\python.exe" -m pip install --upgrade pip
  "%VENV%\Scripts\python.exe" -m pip install -e "%~dp0.."
)
REM --- Start GUI in desired mode (default simulate) ---
set MODE=%1
if "%MODE%"=="" set MODE=simulate
"%VENV%\Scripts\python.exe" -m app --mode %MODE%
endlocal
```

**`bin/launcher.ps1`** (alternate, shows path in console)

```powershell
$Repo = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Venv = Join-Path $Repo 'venv'
if (-not (Test-Path "$Venv\Scripts\python.exe")) {
  py -3 -m venv $Venv
  & "$Venv\Scripts\python.exe" -m pip install --upgrade pip
  & "$Venv\Scripts\python.exe" -m pip install -e $Repo
}
$Mode = if ($args.Count -gt 0) { $args[0] } else { 'simulate' }
& "$Venv\Scripts\python.exe" -m app --mode $Mode
```

> Both launchers log to `logs/app/…` automatically; the GUI has “Open logs folder” under **File**.

---

## Packaging

* **Dev**: venv + editable install (`pip install -e .`)
* **User distribution**: PyInstaller one-file, with `launcher.exe` dropped into `bin/`
* Versioned releases; include **Checksums** + **Release notes**.

---

## What to Merge & How

### What each current repo contributes

* **`trailer_wifi_tuning`**: PowerShell scripts, folder listings; contains the “field” operations mindset and trailer specifics. ([GitHub][1])
* **`wifi_toolkit`**: your intended universal toolkit (not directly viewable here), likely holds the generic GUI/launcher intent.

### Merge steps (no history loss)

1. Choose **`wifi_toolkit`** as the destination repo.
2. Pull `trailer_wifi_tuning` in as a subtree (preserves history):

   ```bash
   git remote add trailer https://github.com/AJPnKW/trailer_wifi_tuning.git
   git fetch trailer
   git subtree add --prefix=legacy/trailer_wifi_tuning trailer main --squash
   ```
3. Move reusable scripts from `legacy/` into `app/core` or `plugins/` after review.
4. Create **`docs/index.md`** & **`docs/standards.md`** (copy your binder pattern). ([GitHub][2])
5. Open issues: “GUI stepper,” “Survey engine,” “UniFi helper,” “Logging (NDJSON),” “Reports,” “Packaging.”

---

## Gaps I’m Closing / Extra Standards to Add

* **Region correctness (Canada/ISED)**: baked into defaults + profile validation; UI blocks illegal channel/width combos.
* **Credential handling**: must use system keyring; redaction in logs (no exceptions).
* **Rollback artifacts**: every `live` apply writes a rollback script + snapshot.
* **Driver/Adapter checks**: surface driver version, capabilities (monitor mode? MIMO? 802.11k/v/r support).
* **Device profiles**: quick switches for *“legacy 2.4 GHz IoT”* and *“hidden SSID”* patterns (with caveats and tests).
* **Guided help**: panel-level “?” with short, concrete tips (band steering, minimum data rate, when to hide an SSID).
* **Telemetry (opt-in)**: anonymous error stats to a local file only (off by default).
* **QA hooks**: unit tests for parsers; simulated fixtures for survey/health; golden-file diffs for reports.
* **Performance**: all long operations run in workers; UI safe-cancels; rate-limited rendering.

---

## “Unknowns” I’ve Anticipated (and covered)

* Users who don’t know channels/widths → **Optimize** suggests + explains tradeoffs.
* Users stuck with park APs they don’t control → **Health/Monitor** plus *client-side mitigation tips* (roaming, preferred band).
* Hidden SSIDs confusion → “If previously joined, how to re-associate” tips in **Help** + checks in **Health**.
* Vendor variance (UniFi, TP-Link CPE, Asuswrt-Merlin) → **plugins/** abstraction; core stays vendor-neutral.

---

## Crisp Next Steps (actionable)

1. **Create/confirm the `wifi_toolkit` repo** (public).
2. Add folders from the layout above; copy your binder docs style into `docs/index.md` + `docs/standards.md` (start with the standards you pasted here). ([GitHub][2])
3. Subtree-merge `trailer_wifi_tuning` into `legacy/` (commands above). ([GitHub][1])
4. Add the launchers (`bin/launcher.bat`, `bin/launcher.ps1`).
5. Scaffold **PyQt5** app with the stepper and logging; wire `simulate/dry_run/live`.
6. Commit `defaults.yaml` and one profile: `profiles/trailer.yaml` (Canada settings enforced).
7. Open GitHub Issues for each module and track with Milestones: *M1 Survey/Health*, *M2 Optimize/Diff*, *M3 Apply/Monitor*, *M4 Reports/Packaging*.

If you want, I can drop in the initial **code scaffold** (PyQt5 app skeleton + logging + stepper) and the **binder-style docs** pages exactly as outlined here. Just say “build the scaffold,” and I’ll deliver the full starter tree (with the `.bat` and `.ps1` included) in one go.

[1]: https://github.com/AJPnKW/trailer_wifi_tuning "GitHub - AJPnKW/trailer_wifi_tuning"
[2]: https://github.com/AJPnKW/binder-hub-93kf1n2z6p8y0w3q/tree/main/docs "binder-hub-93kf1n2z6p8y0w3q/docs at main · AJPnKW/binder-hub-93kf1n2z6p8y0w3q · GitHub"
