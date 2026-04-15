# Group Nine Defense Script and System Handbook

## 1. Opening Script (What to say first)

Good day panel. We are Group Nine, and this is our SmartPOS system for fresh produce with smart weighing scale integration, AI-assisted product recognition, role-based access, and cloud reporting.

Our goal is to solve real store pain points:
- slow and error-prone manual weighing and pricing,
- limited sales visibility,
- no cloud backup/analytics,
- and weak separation between seller and owner functions.

Today we will show how the system works end-to-end:
1. seller transaction flow,
2. AI price inquiry and recognition,
3. cloud synchronization,
4. owner analytics and reports,
5. reliability and troubleshooting.

## 2. Demo Flow (What to show live)

### 2.1 Login and role-based access
Say:
- We enforce role-based access through PIN login.
- Owner sees admin modules; Seller sees selling interface only.

Show:
1. Login as Seller PIN.
2. Show Seller POS screen.
3. Logout.
4. Login as Owner PIN.
5. Show Owner tabs (Inventory, Training, History, Reports, Settings).

### 2.2 Seller transaction flow
Say:
- In selling mode, product can be selected manually or by AI-assisted detection.
- Weight comes from the smart scale and total is computed per kg price.

Show:
1. Place product on scale.
2. Confirm weight updates live.
3. Add to cart.
4. Checkout/print.
5. Show clean receipt totals (PHP currency formatting).

### 2.3 Price Inquiry (without creating sale)
Say:
- Price Inquiry allows staff/customer to estimate cost of multiple items without posting a transaction.

Show:
1. Open PRICE CHECK.
2. Detect/select item and add inquiry entry.
3. Add second item.
4. Show running total updates.
5. Explain this does not write to `sales` unless checkout is executed in Seller POS.

### 2.4 Cloud sync objective
Say:
- The system is offline-first. Transactions are always saved locally first.
- A sync queue then sends records to cloud in the background.
- If internet/cloud is down, data is retained locally and retried.

Show:
1. Owner > Reports > Cloud Sync Status panel.
2. Show pending/failed/synced counts.
3. Click Sync Now.
4. Optionally show Backfill Old Sales for historical records.
5. Show Cloud Reports popup (history, top products, daily summary).

### 2.5 Reporting objective
Say:
- We provide local and cloud analytics for business decision support.

Show:
1. Top Products by Volume chart.
2. Top Products by Transactions chart.
3. Daily Sales Summary table.
4. Cloud History and Cloud Receipt detail popup.

## 3. Core Architecture (How to explain system design)

### 3.1 Design principles
- Offline-first reliability.
- Separation of concerns by modules (`drivers`, `modules`, `ui`, `cloud_sync_server`, `scripts`, `supabase`).
- Shared AI engine instance to avoid repeated heavy model loading.
- Background workers for cloud sync and AI loops where needed.

### 3.2 Data flow summary
1. Seller checks out.
2. Transaction is stored in local SQLite (`data/smart_pos.db`) immediately.
3. A compact sync payload is inserted into `sync_queue`.
4. Cloud worker posts queue rows to `/sync` endpoint.
5. Receiver writes local backup (`cloud_sync_server/received_sync.jsonl`) and optionally pushes to Supabase.
6. Owner views cloud analytics via prebuilt SQL views.

## 4. AI Recognition Details (Important technical discussion)

### 4.1 Recognition stack used
- Feature extractor: **MobileNetV2** (TensorFlow/Keras), `include_top=False`, `pooling='avg'`, input size 224x224.
- Classifier: **KNeighborsClassifier** from scikit-learn with distance weighting.
- Training data storage: `recognition_profiles.pkl` (feature vectors + labels).

### 4.2 How recognition works
1. Camera frame(s) are captured from 1-3 cameras.
2. Candidate object regions are detected using image processing:
   - grayscale + blur,
   - background intensity difference + Otsu threshold,
   - HSV saturation mask,
   - morphology + contour filtering (area, aspect ratio, fill ratio).
3. Regions are cropped and converted to features by MobileNetV2.
4. KNN predicts label + confidence.
5. Multi-frame/multi-camera votes are fused for robust final label.

### 4.3 Why this is appropriate
- Lightweight compared to training a deep classifier from scratch.
- Works with small custom datasets.
- Easy incremental updates by adding profiles from Admin > Training.

## 5. Cloud and Database Details

### 5.1 Local database
- Engine: SQLite.
- Primary tables:
  - `products`
  - `sales`
  - `users`
  - `sync_queue`

### 5.2 Cloud sync reliability model
- Local write-first, cloud async second.
- Retry with `retry_count` and max retries.
- Sync status exposed in Owner reports.
- Manual Sync Now and Backfill Old Sales controls.

### 5.3 Supabase objects
- Base event table: `smartpos_sync_events`.
- Owner-focused reporting views:
  - `owner_history`
  - `owner_top_products_by_volume`
  - `owner_top_products_by_transactions`
  - `owner_daily_summary`
  - `owner_receipt_lines`

## 6. Folder and File Guide (What each folder/file is for)

## 6.1 Root-level important files
- `main.py`: App bootstrap, fullscreen setup, shared component initialization, page routing.
- `config.py`: Central configuration and environment-driven settings.
- `requirements.txt`: Python dependencies for main app.
- `.env.supabase`: Local Supabase secrets (not for commit).
- `.env.supabase.example`: Template of required cloud env variables.
- `.gitignore`: Prevents committing secrets, venv, caches.
- `recognition_profiles.pkl`: Trained AI profile vectors and labels.

## 6.2 `assets/`
- Static UI assets (images like QR code, logos, etc.).

## 6.3 `drivers/`
- Hardware and device interfaces.
- `camera_driver.py`: Multi-camera detection, frame buffering, UI composite frame.
- `scale_driver.py`: Serial communication with Arduino scale, smoothing/filtering, tare.
- `printer_driver.py`: Receipt text formatting and print output.
- `hx711.py`: HX711 helper interface used by calibration/testing tools.

## 6.4 `modules/`
- Core business logic and system services.
- `db_manager.py`: SQLite schema, CRUD operations, transactions, history, sync queue.
- `ai_engine.py`: MobileNetV2 features, KNN classifier, training import/capture, inference.
- `cloud_sync.py`: Background worker that flushes queued local records to cloud endpoint.
- `cloud_sync.py`: also handles retries and sync status.

## 6.5 `ui/`
- All Tkinter screens/components.
- `login_window.py`: PIN login and role handoff.
- `seller_pos.py`: Seller mode UI, AI/manual item selection, cart, checkout flow.
- `admin_dashboard.py`: Owner mode tabs for inventory/training/history/reports/settings.
- `price_inquiry.py`: Inquiry-only estimator with running list and no forced sale.
- `customer_display.py`: Secondary customer-facing display (total, current item, overlays).
- `styles.py`: shared ttk style/theme setup.
- `virtual_keyboard.py`: on-screen keyboard utility.

## 6.6 `data/`
- Runtime local data.
- `smart_pos.db`: primary SQLite database.
- `scale_config.txt`: persisted scale calibration factor.
- `last_receipt.txt`: last generated receipt content snapshot.

## 6.7 `cloud_sync_server/`
- Lightweight FastAPI receiver for cloud sync ingestion.
- `app.py`: `/sync` and `/health` endpoints; optional Supabase write-through.
- `received_sync.jsonl`: append-only local backup of received sync events.
- `requirements.txt`: dependencies for receiver service.

## 6.8 `supabase/`
- SQL setup and maintenance scripts.
- `bootstrap_cloud.sql`: creates/refreshes cloud table + owner reporting views.
- `remove_cloud_objects.sql`: cleanup/reset helper script.
- `reports_views.sql`: guidance/reference for reporting views.

## 6.9 `scripts/`
- Operational helper scripts for demo and maintenance.
- `start_cloud_receiver.sh`: launches local cloud receiver.
- `start_pos_with_local_cloud.sh`: starts POS with cloud env defaults.
- `verify_cloud_sync.sh`: end-to-end sync verification.
- `view_local_data.sh`: inspect local DB/queue state.
- `view_supabase_data.sh`: inspect raw Supabase event data.
- `view_supabase_reports.sh`: query owner report views quickly.

## 6.10 `tools/`
- Utility/testing scripts.
- `calibrate_scale.py`: raw HX711 calibration helper.
- `test_scale.py`: continuous scale read testing.

## 6.11 Arduino folders
- `Calibration_Sketch/`: calibration firmware sketch.
- `SmartScale_Arduino/`: Arduino code for scale reading pipeline.

## 6.12 `docs/`
- Project documentation and defense material.
- `CLOUD_OBJECTIVE_CHECKLIST.md`: objective mapping and verification steps.
- `SUPABASE_STEP_BY_STEP.md`: full cloud setup guide.
- Thesis PDF and this defense script document.

## 7. Troubleshooting Guide (What to say and do if something fails)

### 7.1 Cloud receiver exits with code 143
Meaning:
- Process was terminated, often because an instance is already running or port is occupied.

Action:
1. Check health endpoint: `http://127.0.0.1:8080/health`.
2. If healthy, continue demo; receiver is already up.
3. If not healthy, restart receiver cleanly.

### 7.2 Cloud sync not moving (pending keeps increasing)
Check:
1. Owner > Reports > Cloud Sync Status.
2. Verify endpoint and API key env variables.
3. Confirm receiver health and internet.

Action:
1. Click Sync Now.
2. If historical data is missing, click Backfill Old Sales then Sync Now.

### 7.3 Supabase reports empty
Check:
1. Run `supabase/bootstrap_cloud.sql` in Supabase SQL editor.
2. Confirm `smartpos_sync_events` contains rows.

Action:
1. Backfill and sync from app.
2. Re-open Cloud Reports.

### 7.4 AI not detecting product
Check:
1. Ensure camera feed is active.
2. Ensure enough weight is on scale (AI gate).
3. Ensure profiles exist (`recognition_profiles.pkl` loaded).

Action:
1. Train/import profiles from Admin > Training.
2. Improve lighting and product framing.
3. Retry with cleaner background.

### 7.5 Scale unstable or inaccurate
Check:
1. Tare/zero first.
2. Confirm wiring and serial connection.
3. Check calibration factor in `data/scale_config.txt`.

Action:
1. Use `tools/calibrate_scale.py`.
2. Re-test with known weight.

### 7.6 Printer formatting issue
Check:
1. Verify receipt output in `data/last_receipt.txt`.
2. Confirm driver encoding-safe totals (PHP labels).

## 8. Defense Q&A Ready Answers (sample lines)

Q: Why not write directly to cloud only?
A: We use offline-first local write to prevent sales loss during network issues. Cloud sync is asynchronous for resilience.

Q: Why MobileNetV2 + KNN?
A: MobileNetV2 gives compact, high-quality feature vectors, and KNN is fast to retrain with small custom produce datasets.

Q: How do you guarantee data consistency?
A: Every completed sale is written to SQLite and queued with transaction payload. Retries and status tracking prevent silent drops.

Q: How is security handled?
A: Role-based PIN access is enforced. Cloud secrets are environment-based and excluded from repository commits.

## 9. Recommended Actual Defense Sequence (10-15 minutes)

1. Problem statement (1 min).
2. Architecture overview (2 min).
3. Seller live demo + receipt (3 min).
4. Price Inquiry objective demo (1.5 min).
5. Owner reports + cloud sync + cloud reports demo (3 min).
6. Troubleshooting and reliability proof (2 min).
7. Q&A (remaining time).

## 10. Final Closing Script

In summary, our SmartPOS implementation satisfies the stated objectives:
- role-based operation,
- AI-assisted product workflow,
- inquiry without forced sale,
- local reliability with cloud synchronization,
- and actionable analytics for owners.

The design is practical for real fresh-produce operations and robust enough for intermittent connectivity environments.

Thank you.
