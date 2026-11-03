import asyncio
import logging
import threading

logger = logging.getLogger(__name__)


class SupabaseProductsListener:
    def __init__(self, db, url, service_role_key, on_change=None):
        self.db = db
        self.url = str(url or "").strip()
        self.service_role_key = str(service_role_key or "").strip()
        self.on_change = on_change
        self._stop_event = threading.Event()
        self._thread = None

    def start(self):
        if not self.url or not self.service_role_key:
            logger.warning("Supabase products listener disabled: missing Supabase configuration.")
            return
        if self._thread and self._thread.is_alive():
            return

        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run,
            name="supabase-products-listener",
            daemon=True,
        )
        self._thread.start()
        logger.info("Supabase products listener starting.")

    def stop(self):
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=3.0)
        self._thread = None

    def _run(self):
        try:
            asyncio.run(self._listen())
        except Exception as listener_error:
            if not self._stop_event.is_set():
                logger.error("Supabase products listener stopped: %s", listener_error)

    async def _listen(self):
        try:
            from supabase import create_async_client
        except ImportError as import_error:
            logger.error(
                "Supabase products listener unavailable; install the 'supabase' package: %s",
                import_error,
            )
            return

        client = await create_async_client(self.url, self.service_role_key)
        channel = client.channel("smartpos-products")

        def on_product_change(payload):
            try:
                record = payload.get("data", {}).get("record", {})
                if not isinstance(record, dict) or record.get("id") is None:
                    logger.warning("Ignoring malformed products realtime payload: %s", payload)
                    return

                event_type = str(payload.get("eventType") or "UPDATE").upper()
                old_record = payload.get("data", {}).get("old_record", {})
                if not isinstance(old_record, dict):
                    old_record = {}
                changed = self.db.apply_cloud_product_change(
                    record,
                    event_type=event_type,
                    old_record=old_record,
                )
                if changed and self.on_change:
                    self.on_change(record)
            except Exception as callback_error:
                logger.error("Failed to apply products realtime payload: %s", callback_error)

        channel.on_postgres_changes(
            event="*",
            schema="public",
            table="products",
            callback=on_product_change,
        )
        await channel.subscribe()
        logger.info("Supabase products listener subscribed.")

        while not self._stop_event.is_set():
            await asyncio.sleep(0.5)

        try:
            await channel.unsubscribe()
        except Exception as unsubscribe_error:
            logger.warning("Supabase products listener unsubscribe failed: %s", unsubscribe_error)
