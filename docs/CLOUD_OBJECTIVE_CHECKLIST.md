# SmartPOS Objective Completion Checklist

This checklist aligns implementation and validation with the thesis objectives.

For full free Supabase setup, see: SUPABASE_STEP_BY_STEP.md

## Zero-Setup Quickstart (Free Local Demo)

If you want the fastest path, use the prepared scripts:

1. Start cloud receiver:
  ./scripts/start_cloud_receiver.sh
2. In a second terminal, launch POS with cloud sync enabled:
  ./scripts/start_pos_with_local_cloud.sh
3. In a third terminal, run end-to-end cloud sync check:
  ./scripts/verify_cloud_sync.sh

Default local endpoint used by scripts: http://127.0.0.1:8080/sync
Default API key used by scripts: thesis-demo-key

## 1) Cloud Sync Objective (Sales Tracking to Cloud)

Status: Implemented (offline-first queue + worker)

### Runtime environment variables

Set these before running the app:

- SMARTPOS_CLOUD_SYNC_ENABLED=1
- SMARTPOS_CLOUD_SYNC_ENDPOINT=https://your-cloud-endpoint.example/sync
- SMARTPOS_CLOUD_SYNC_API_KEY=your-api-token

Optional tuning:

- SMARTPOS_CLOUD_SYNC_INTERVAL_SECONDS=10
- SMARTPOS_CLOUD_SYNC_TIMEOUT_SECONDS=8
- SMARTPOS_CLOUD_SYNC_BATCH_SIZE=25
- SMARTPOS_CLOUD_SYNC_MAX_RETRIES=10

### Verification steps

1. Start app and log in as Seller.
2. Complete a sample transaction.
3. Log in as Owner and open Reports tab.
4. Confirm Cloud Sync Status card appears.
5. Click SYNC NOW and verify pending count decreases.
6. Verify payload reached your endpoint.

### Included sample cloud receiver (for testing or starter deployment)

Repo includes a minimal FastAPI receiver:

- cloud_sync_server/app.py
- cloud_sync_server/requirements.txt

Run locally:

1. cd cloud_sync_server
2. pip install -r requirements.txt
3. export SMARTPOS_SERVER_API_KEY=your-api-token
4. uvicorn app:app --host 0.0.0.0 --port 8080

Set POS endpoint:

- SMARTPOS_CLOUD_SYNC_ENDPOINT=http://<server-ip>:8080/sync
- SMARTPOS_CLOUD_SYNC_API_KEY=your-api-token

Health check:

- GET http://<server-ip>:8080/health

### Payload format sent by worker

{
  "queue_id": 1,
  "entity_type": "sales_transaction",
  "payload": {
    "timestamp": "2026-04-09 10:00:00",
    "transaction_id": "TXN-001",
    "payment_method": "Cash",
    "seller": {
      "pin": "1111",
      "name": "Seller Name",
      "role": "Seller"
    },
    "items": [
      {
        "product_name": "Apple",
        "weight": 1.25,
        "total_price": 187.50
      }
    ]
  },
  "sent_at": "2026-04-09 10:00:03"
}

## 2) Price Inquiry Objective (Multiple Items Without Sale)

Status: Implemented

### Verification steps

1. Open PRICE CHECK.
2. Detect/select first item and click ADD ITEM.
3. Detect/select another item and click ADD ITEM.
4. Confirm inquiry list contains multiple rows.
5. Confirm Running Total updates correctly.
6. Confirm no sales transaction is created unless checkout is done in Seller POS.

## 3) Reporting Objective (Fastest-Moving Items)

Status: Implemented

### Verification steps

1. Complete several sales with different products.
2. Open Owner > Reports.
3. Confirm two charts are shown:
   - Top Products by Volume (kg)
   - Top Products by Transactions
4. Confirm Daily Sales Summary table updates.

## 4) Role-Based Access Objective

Status: Implemented

### Verification steps

1. Login with Owner PIN.
2. Confirm access to Inventory, Training, History, Reports, Settings.
3. Login with Seller PIN.
4. Confirm Seller POS view and no owner admin features.

## 5) Receipt Objective (Currency Formatting)

Status: Implemented

### Verification steps

1. Complete a cash transaction and print receipt.
2. Confirm GRAND TOTAL, CASH, CHANGE print with "PHP" and no leading '?'.

## Notes

- Transactions always save locally first (SQLite), then sync in background.
- If network/cloud is unavailable, sales continue locally.
- Failed sync records remain queued for retry.
