"""
Entidades de Domínio
"""
from .alert import Alert, AlertCategory, AlertSeverity
from .event import EventType, SecurityEvent
from .file_scan import FileScanResult, ScanStatus
from .threat_intelligence import IOC, IOCSource, IOCType

__all__ = [
    "Alert",
    "AlertSeverity",
    "AlertCategory",
    "FileScanResult",
    "ScanStatus",
    "SecurityEvent",
    "EventType",
    "IOC",
    "IOCType",
    "IOCSource",
]

