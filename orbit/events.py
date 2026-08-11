"""Event dispatcher system for the Orbit client.

Provides :class:`EventDispatcher`, a mixin that allows registering event
handlers via decorators, inspired by discord.py.

Example::

    from orbit import Client

    client = Client()

    @client.event
    async def on_ready():
        print("Connected!")

    @client.event
    async def on_message(message):
        print(f"New message: {message}")

    @client.listen
    async def on_message(message):
        print("Also sees every message")
"""
from __future__ import annotations

import asyncio
import logging
import traceback
from typing import Any, Callable

logger = logging.getLogger("orbit.events")


class EventDispatcher:
    """Mixin that provides the event decorator system.

    Supports async and sync handlers, decorator-based registration,
    positional and named dispatch arguments, and listener removal.

    Follows the discord.py philosophy:
    - ``@dispatcher.event`` registers a **single** handler per event.
      Registering again replaces the previous one.
    - ``@dispatcher.listen`` allows **multiple** handlers for the same event.
    - ``@dispatcher.once`` registers a handler that fires only once.

    Can be used standalone or inherited by :class:`~orbit.Client`.

    Example::

        dispatcher = EventDispatcher()

        @dispatcher.event
        async def on_ready():
            print("Ready!")

        await dispatcher.dispatch("ready")
    """

    def __init__(self) -> None:
        self._listeners: dict[str, list[Callable[..., Any]]] = {}
        self._once_listeners: dict[str, list[Callable[..., Any]]] = {}
        self._event_handler: dict[str, Callable[..., Any]] = {}

    # --- Decorators ---

    def event(self, name: str | Callable[..., Any] | None = None) -> Callable[..., Any]:
        """Decorator to register the main handler for an event.

        Only **one** handler can be registered per event with this
        decorator. Registering again replaces the previous handler.

        The event name is derived from the function name by default
        (e.g. ``on_message`` → event ``on_message``). Pass a name
        to override::

            @client.event
            async def on_message(msg):
                ...

            @client.event('custom_event')
            async def handler(data):
                ...

        Args:
            name: Event name. If None, uses the function name.

        Returns:
            The decorator, which returns the original function unchanged.
        """

        if callable(name):
            self._event_handler[name.__name__] = name
            return name

        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            event_name = name or func.__name__
            self._event_handler[event_name] = func
            return func
        return decorator

    def listen(self, name: str | Callable[..., Any] | None = None) -> Callable[..., Any]:
        """Decorator to register an additional handler for an event.

        Unlike :meth:`event`, this allows **multiple** handlers for
        the same event. Use this when you want more than one callback
        to fire on the same event (e.g. logging + business logic)::

            @client.listen
            async def on_message(msg):
                log(msg)

            @client.listen
            async def on_message(msg):
                process(msg)

        Args:
            name: Event name. If None, uses the function name.
        """
        # Used as @listen without parentheses
        if callable(name):
            event_name = name.__name__
            if event_name not in self._listeners:
                self._listeners[event_name] = []
            self._listeners[event_name].append(name)
            return name

        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            event_name = name or func.__name__
            if event_name not in self._listeners:
                self._listeners[event_name] = []
            self._listeners[event_name].append(func)
            return func
        return decorator

    def once(self, name: str | Callable[..., Any] | None = None) -> Callable[..., Any]:
        """Decorator to register a handler that fires only once.

        After the first dispatch, the handler is removed automatically::

            @client.once
            async def on_ready():
                print("Runs only once!")

        Args:
            name: Event name. If None, uses the function name.
        """
        # Used as @once without parentheses
        if callable(name):
            event_name = name.__name__
            if event_name not in self._once_listeners:
                self._once_listeners[event_name] = []
            self._once_listeners[event_name].append(name)
            return name

        def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
            event_name = name or func.__name__
            if event_name not in self._once_listeners:
                self._once_listeners[event_name] = []
            self._once_listeners[event_name].append(func)
            return func
        return decorator

    # --- Dispatch ---

    async def dispatch(self, event_name: str, *args: Any, **kwargs: Any) -> None:
        """Dispatch an event to all registered handlers.

        Calls handlers in this order:
        1. The main ``@event`` handler (if any)
        2. All ``@listen`` handlers
        3. All ``@once`` handlers (then removes them)
        4. All ``*`` wildcard handlers (receive event name as first arg)

        Sync handlers are called directly; async handlers are awaited.
        Errors in handlers are logged but do not stop other handlers
        from running.

        Args:
            event_name: The event name.
            *args: Positional arguments passed to handlers.
            **kwargs: Keyword arguments passed to handlers.
        """
        # Main @event handler
        main_handler = self._event_handler.get(event_name)
        # @listen handlers
        listen_handlers = list(self._listeners.get(event_name, []))
        # @once handlers (consumed on dispatch)
        once_handlers = list(self._once_listeners.pop(event_name, []))
        # Wildcard handlers registered with name "*"
        wildcard = list(self._listeners.get("*", []))

        all_handlers = []
        if main_handler:
            all_handlers.append(main_handler)
        all_handlers.extend(listen_handlers)
        all_handlers.extend(once_handlers)

        for func in all_handlers:
            try:
                result = func(*args, **kwargs)
                if asyncio.iscoroutine(result):
                    await result
            except Exception as e:
                logger.error(
                    "Error in handler %r for event %s: %s",
                    func.__qualname__,
                    event_name,
                    e,
                )
                traceback.print_exc()

        for func in wildcard:
            try:
                result = func(event_name, args, kwargs)
                if asyncio.iscoroutine(result):
                    await result
            except Exception as e:
                logger.error(
                    "Error in wildcard handler %r: %s",
                    func.__qualname__,
                    e,
                )
                traceback.print_exc()

    # --- Removal ---

    def remove_listener(self, event_name: str, callback: Callable[..., Any]) -> None:
        """Remove a specific listener from an event.

        Works for both ``@listen`` and ``@once`` handlers. Does not
        affect the main ``@event`` handler, use re-registration for that.

        Args:
            event_name: The event name.
            callback: The registered function to remove.
        """
        if event_name in self._listeners:
            self._listeners[event_name] = [
                cb for cb in self._listeners[event_name] if cb != callback
            ]
        if event_name in self._once_listeners:
            self._once_listeners[event_name] = [
                cb for cb in self._once_listeners[event_name] if cb != callback
            ]

    def remove_all_listeners(self, event_name: str | None = None) -> None:
        """Remove all listeners.

        Args:
            event_name: If provided, removes only listeners for this event.
                       If None, removes all listeners for all events.
        """
        if event_name is None:
            self._listeners.clear()
            self._once_listeners.clear()
        else:
            self._listeners.pop(event_name, None)
            self._once_listeners.pop(event_name, None)

    # --- Introspection ---

    def listener_count(self, event_name: str) -> int:
        """Return the number of listeners registered for an event.

        Counts ``@listen`` and ``@once`` handlers. Does not count
        the main ``@event`` handler.

        Args:
            event_name: The event name.
        """
        count = len(self._listeners.get(event_name, []))
        count += len(self._once_listeners.get(event_name, []))
        return count

    def has_listener(self, event_name: str) -> bool:
        """Check if there is at least one listener for an event.

        Checks ``@listen``, ``@once``, and ``@event`` handlers.

        Args:
            event_name: The event name.
        """
        if event_name in self._event_handler:
            return True
        return self.listener_count(event_name) > 0
