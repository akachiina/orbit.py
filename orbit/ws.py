"""WebSocket client for real-time events.

Handles connection to the Orbit WebSocket server for receiving
live messages, typing indicators, notifications, and other real-time events.
"""
from __future__ import annotations

import asyncio
import json
import logging
from typing import Any, Callable, Optional

import aiohttp

logger = logging.getLogger("orbit.ws")


class WebSocketClient:
    """Manages a WebSocket connection to the Orbit API.

    Provides event-based subscription for real-time features:
    - Incoming messages
    - Typing indicators
    - Notifications
    - Online status changes

    Usage::

        ws = WebSocketClient(url="wss://api.redeorbit.com/ws", token="...")
        ws.on("message", my_handler)
        await ws.connect()
        # ... later
        await ws.close()

    Args:
        url: WebSocket server URL.
        token: Authentication JWT token.
        reconnect: Whether to auto-reconnect on disconnect.
        reconnect_delay: Seconds between reconnect attempts.
    """

    def __init__(
        self,
        url: str,
        token: str,
        *,
        reconnect: bool = True,
        reconnect_delay: float = 5.0,
    ) -> None:
        self._url = url
        self._token = token
        self._reconnect = reconnect
        self._reconnect_delay = reconnect_delay
        self._session: Optional[aiohttp.ClientSession] = None
        self._ws: Optional[aiohttp.ClientWebSocketResponse] = None
        self._listeners: dict[str, list[Callable]] = {}
        self._running = False
        self._task: Optional[asyncio.Task] = None

    @property
    def connected(self) -> bool:
        """Whether the WebSocket is currently connected."""
        return self._ws is not None and not self._ws.closed

    def on(self, event: str, callback: Callable) -> None:
        """Register an event listener.

        Supported events:
        - ``message`` - new message received
        - ``typing`` - typing indicator
        - ``notification`` - new notification
        - ``presence`` - user online/offline status change
        - ``connect`` - connection established
        - ``disconnect`` - connection lost
        - ``error`` - error occurred
        - ``*`` - all events

        Args:
            event: Event name.
            callback: Async or sync callable that receives the event data.
        """
        if event not in self._listeners:
            self._listeners[event] = []
        self._listeners[event].append(callback)

    def off(self, event: str, callback: Optional[Callable] = None) -> None:
        """Remove event listener(s).

        Args:
            event: Event name.
            callback: Specific callback to remove, or None to remove all for event.
        """
        if event not in self._listeners:
            return
        if callback is None:
            self._listeners[event] = []
        else:
            self._listeners[event] = [
                cb for cb in self._listeners[event] if cb != callback
            ]

    async def _emit(self, event: str, data: Any = None) -> None:
        """Emit an event to all registered listeners."""
        # Emit to specific event listeners
        for cb in self._listeners.get(event, []):
            try:
                result = cb(data)
                if asyncio.iscoroutine(result):
                    await result
            except Exception as e:
                logger.error("Error in event listener for %s: %s", event, e)

        # Emit to wildcard listeners
        for cb in self._listeners.get("*", []):
            try:
                result = cb({"event": event, "data": data})
                if asyncio.iscoroutine(result):
                    await result
            except Exception as e:
                logger.error("Error in wildcard listener: %s", e)

    async def connect(self) -> None:
        """Connect to the WebSocket server.

        Starts a background task that maintains the connection
        and dispatches events.
        """
        if self._task and not self._task.done():
            return
        self._running = True
        self._task = asyncio.create_task(self._run())

    async def _run(self) -> None:
        """Main connection loop with auto-reconnect."""
        while self._running:
            try:
                await self._connect_once()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("WebSocket error: %s", e)
                await self._emit("error", {"error": str(e)})

            if self._running and self._reconnect:
                logger.info(
                    "Reconnecting in %.1f seconds...", self._reconnect_delay
                )
                await asyncio.sleep(self._reconnect_delay)
            else:
                break

    async def _connect_once(self) -> None:
        """Single connection attempt."""
        headers = {
            "Authorization": f"Bearer {self._token}",
            "User-Agent": "OrbitApp/1.0 (Android)",
        }

        self._session = aiohttp.ClientSession()
        try:
            async with self._session.ws_connect(
                self._url, headers=headers
            ) as ws:
                self._ws = ws
                logger.info("Connected to %s", self._url)
                await self._emit("connect")

                async for msg in ws:
                    if msg.type == aiohttp.WSMsgType.TEXT:
                        await self._handle_message(msg.data)
                    elif msg.type == aiohttp.WSMsgType.ERROR:
                        logger.error(
                            "WebSocket error: %s", ws.exception()
                        )
                        await self._emit("error", {"error": str(ws.exception())})
                        break
                    elif msg.type in (
                        aiohttp.WSMsgType.CLOSED,
                        aiohttp.WSMsgType.CLOSING,
                    ):
                        break

                await self._emit("disconnect")
                logger.info("WebSocket disconnected")
        finally:
            self._ws = None
            if self._session and not self._session.closed:
                await self._session.close()
            self._session = None

    async def _handle_message(self, raw: str) -> None:
        """Parse and dispatch a WebSocket message."""
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            logger.warning("Invalid JSON received: %s", raw[:100])
            return

        event_type = data.get("type", data.get("event", "unknown"))
        logger.debug("Received event: %s", event_type)

        # Dispatch based on event type
        if event_type in ("message", "new_message", "chat_message"):
            await self._emit("message", data)
        elif event_type in ("typing", "typing_indicator"):
            await self._emit("typing", data)
        elif event_type in ("notification", "push_notification"):
            await self._emit("notification", data)
        elif event_type in ("presence", "online_status", "user_status"):
            await self._emit("presence", data)
        else:
            # Emit as raw event for unknown types
            await self._emit(event_type, data)

    async def send(self, data: dict[str, Any]) -> None:
        """Send data through the WebSocket.

        Args:
            data: Dictionary to send as JSON.
        """
        if not self.connected:
            raise RuntimeError("WebSocket is not connected")
        await self._ws.send_json(data)

    async def close(self) -> None:
        """Close the WebSocket connection."""
        self._running = False
        if self._task and not self._task.done():
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        if self._ws and not self._ws.closed:
            await self._ws.close()
        if self._session and not self._session.closed:
            await self._session.close()
        self._ws = None
        self._session = None

    async def __aenter__(self) -> WebSocketClient:
        await self.connect()
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()
