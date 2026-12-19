from __future__ import annotations

from typing import Sequence

from .interfaces import OrderEventPublisher, OrderObserver, OrderSnapshot


class ObserverOrderEvents(OrderEventPublisher):
    def __init__(self, observers: Sequence[OrderObserver] = ()) -> None:
        self._observers: list[OrderObserver] = list(observers)

    def attach(self, observer: OrderObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer: OrderObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event_type: str, snapshot: OrderSnapshot) -> None:
        for observer in list(self._observers):
            observer.update(event_type, snapshot)
