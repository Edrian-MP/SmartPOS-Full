import asyncio
import logging
import threading

from supabase import create_async_client


logger = logging.getLogger(__name__)


class SupabaseAdjustmentsListener:
    def __init__(self, db, url, service_role_key, on_change=None):
        self.db = db
        self.url = str(url or "").strip()
        self.service_role_key = str(service_role_key or "").strip()
        self.on_change = on_change
        self._stop_event = threading.Event()
        self._thread = None

    def start(self):
        if not self.url or not self.service_role_key:
            logger.warning("Supabase adjustments listener disabled: missing Supabase configuration.")
            return
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run,
            name="supabase-adjustments-listener",
            daemon=True,
        )
        self._thread.start()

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
                logger.error("Supabase adjustments listener stopped: %s", listener_error)

    async def _listen(self):
        client = await create_async_client(self.url, self.service_role_key)
        watermark_row = self.db.get_sync_state("last_adj_id")
        watermark = int(watermark_row or 0)
        response = await (
            client.table("inventory_adjustments")
            .select("id,product_name,quantity,adjustment_type,notes,timestamp,client_id")
            .gt("id", watermark)
            .order("id")
            .execute()
        )
        for record in response.data or []:
            self._apply(record)

        channel = client.channel("smartpos-adjustments")
        channel.on_postgres_changes(
            event="INSERT",
            schema="public",
            table="inventory_adjustments",
            callback=self._on_adjustment,
        )
        await channel.subscribe()
        logger.info("Supabase inventory adjustments listener subscribed.")

        while not self._stop_event.is_set():
            await asyncio.sleep(0.5)

        try:
            await channel.unsubscribe()
        except Exception as unsubscribe_error:
            logger.warning("Supabase adjustments listener unsubscribe failed: %s", unsubscribe_error)

    def _on_adjustment(self, payload):
        try:
            record = payload.get("data", {}).get("record", {})
            self._apply(record)
        except Exception as callback_error:
            logger.error("Failed to process inventory adjustment payload: %s", callback_error)

    def _apply(self, record):
        changed = self.db.apply_cloud_inventory_adjustment(record)
        if changed and self.on_change:
            self.on_change(record)
