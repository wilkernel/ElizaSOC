"""
Interface EventRepository - Contrato para repositório de eventos
"""
from abc import ABC, abstractmethod
from datetime import datetime

from ..entities.event import EventType, SecurityEvent


class EventRepository(ABC):
    """Interface para repositório de eventos de segurança"""
    
    @abstractmethod
    def save(self, event: SecurityEvent) -> SecurityEvent:
        """Salva um evento"""
        pass
    
    @abstractmethod
    def find_by_id(self, event_id: str) -> SecurityEvent | None:
        """Busca evento por ID"""
        pass
    
    @abstractmethod
    def find_all(
        self,
        limit: int = 100,
        offset: int = 0,
        event_type: EventType | None = None,
        source: str | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> list[SecurityEvent]:
        """Busca eventos com filtros"""
        pass
    
    @abstractmethod
    def find_related_events(self, event_id: str) -> list[SecurityEvent]:
        """Busca eventos relacionados"""
        pass

