"""
Interface AlertRepository - Contrato para repositório de alertas
"""
from abc import ABC, abstractmethod
from datetime import datetime

from ..entities.alert import Alert, AlertCategory, AlertSeverity


class AlertRepository(ABC):
    """Interface para repositório de alertas"""
    
    @abstractmethod
    def save(self, alert: Alert) -> Alert:
        """Salva um alerta"""
        pass
    
    @abstractmethod
    def find_by_id(self, alert_id: str) -> Alert | None:
        """Busca alerta por ID"""
        pass
    
    @abstractmethod
    def find_all(
        self,
        limit: int = 100,
        offset: int = 0,
        category: AlertCategory | None = None,
        severity: AlertSeverity | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> list[Alert]:
        """Busca alertas com filtros"""
        pass
    
    @abstractmethod
    def find_by_signature(self, signature: str, limit: int = 100) -> list[Alert]:
        """Busca alertas por assinatura"""
        pass
    
    @abstractmethod
    def find_by_ip(self, ip: str, limit: int = 100) -> list[Alert]:
        """Busca alertas por IP"""
        pass
    
    @abstractmethod
    def count(
        self,
        category: AlertCategory | None = None,
        severity: AlertSeverity | None = None,
    ) -> int:
        """Conta alertas com filtros"""
        pass

