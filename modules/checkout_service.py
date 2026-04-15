import datetime
import logging
import random
import threading
import time

import config


logger = logging.getLogger(__name__)


class CheckoutService:
    def __init__(self, db, printer):
        self.db = db
        self.printer = printer

        self.print_max_retries = max(1, int(getattr(config, "PRINT_MAX_RETRIES", 5)))
        self.print_retry_base_seconds = max(1, int(getattr(config, "PRINT_RETRY_BASE_SECONDS", 5)))
        self.print_retry_max_seconds = max(
            self.print_retry_base_seconds,
            int(getattr(config, "PRINT_RETRY_MAX_SECONDS", 180)),
        )
        self.print_retry_jitter_seconds = max(
            0.0,
            float(getattr(config, "PRINT_RETRY_JITTER_SECONDS", 0.75)),
        )

    def _compute_print_backoff_seconds(self, retry_count):
        exp_delay = self.print_retry_base_seconds * (2 ** max(0, int(retry_count)))
        bounded = min(float(self.print_retry_max_seconds), float(exp_delay))
        if self.print_retry_jitter_seconds > 0:
            bounded += random.uniform(0.0, self.print_retry_jitter_seconds)
        return max(1.0, bounded)

    def _format_retry_time(self, delay_seconds):
        next_ts = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=float(delay_seconds))
        return next_ts.strftime("%Y-%m-%d %H:%M:%S")

    def _print_from_payload(self, payload):
        cart = payload.get("cart") or []
        grand_total = float(payload.get("grand_total") or 0.0)
        tendered = payload.get("tendered")
        payment_method = str(payload.get("payment_method") or "Cash")
        transaction_id = str(payload.get("transaction_id") or "")
        seller_name = str(payload.get("seller_name") or "")

        self.printer.print_receipt(
            cart,
            grand_total,
            tendered,
            payment_method,
            transaction_id,
            seller_name,
            async_mode=False,
        )

    def _attempt_print_job(self, transaction_id):
        tx_id = str(transaction_id or "").strip()
        if not tx_id:
            return False, "Missing transaction ID"

        job = self.db.get_print_job(tx_id)
        if not job:
            return True, "No pending print job."

        try:
            self._print_from_payload(job.get("payload") or {})
            self.db.mark_print_job_printed(tx_id)
            logger.info("Receipt printed tx_id=%s", tx_id)
            return True, "Receipt printed."
        except Exception as print_error:
            next_retry_count = int(job.get("retry_count") or 0) + 1
            permanent = next_retry_count >= self.print_max_retries
            if permanent:
                next_attempt_at = None
            else:
                next_attempt_at = self._format_retry_time(
                    self._compute_print_backoff_seconds(job.get("retry_count") or 0)
                )

            self.db.mark_print_job_failed(
                tx_id,
                str(print_error),
                retry_count=next_retry_count,
                next_attempt_at=next_attempt_at,
                permanent=permanent,
            )
            logger.warning(
                "Receipt print failed tx_id=%s retry_count=%s permanent=%s error=%s",
                tx_id,
                next_retry_count,
                permanent,
                print_error,
            )
            if permanent:
                return False, "Receipt failed permanently."
            return False, "Receipt failed and was queued for retry."

    def complete_checkout(
        self,
        cart,
        total,
        tendered,
        payment_method,
        user_info=None,
        transaction_id=None,
    ):
        tx_id = str(
            transaction_id
            or datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d%H%M%S%f")
        )

        checkout_result = self.db.create_checkout_transaction(
            cart,
            payment_method,
            tx_id,
            user_info=user_info or {},
            total_amount=total,
            tendered=tendered,
            create_print_job=True,
        )

        print_ok, print_message = self._attempt_print_job(tx_id)

        return {
            "ok": True,
            "transaction_id": tx_id,
            "total_amount": float(checkout_result.get("total_amount") or 0.0),
            "sync_event_id": str(checkout_result.get("sync_event_id") or ""),
            "queue_id": int(checkout_result.get("queue_id") or 0),
            "print_ok": bool(print_ok),
            "print_message": str(print_message),
        }

    def replay_pending_print_jobs(self, limit=10):
        jobs = self.db.get_due_print_jobs(limit=limit, max_retries=self.print_max_retries)
        if not jobs:
            return 0, 0

        printed_count = 0
        failed_count = 0

        for job in jobs:
            tx_id = str(job.get("transaction_id") or "")
            if not tx_id:
                failed_count += 1
                continue

            ok, _message = self._attempt_print_job(tx_id)
            if ok:
                printed_count += 1
            else:
                failed_count += 1

        return printed_count, failed_count


class PrintRetryWorker:
    def __init__(self, checkout_service, interval_seconds=15, batch_size=10):
        self.checkout_service = checkout_service
        self.interval_seconds = max(5, int(interval_seconds or 15))
        self.batch_size = max(1, int(batch_size or 10))

        self._stop_event = threading.Event()
        self._thread = None

    def start(self):
        if self._thread and self._thread.is_alive():
            return

        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()
        logger.info("Print retry worker started interval=%ss", self.interval_seconds)

    def stop(self):
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.5)
            logger.info("Print retry worker stopped")

    def _run_loop(self):
        while not self._stop_event.is_set():
            try:
                printed_count, failed_count = self.checkout_service.replay_pending_print_jobs(
                    limit=self.batch_size
                )
                if printed_count > 0 or failed_count > 0:
                    logger.info(
                        "Print replay cycle done printed=%s failed=%s",
                        printed_count,
                        failed_count,
                    )
            except Exception as e:
                logger.warning("Print replay cycle failed: %s", e)

            remaining = float(self.interval_seconds)
            while remaining > 0 and not self._stop_event.is_set():
                step = min(1.0, remaining)
                time.sleep(step)
                remaining -= step
