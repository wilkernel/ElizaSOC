"""
Interface FileScanRepository - Contrato para repositório de escaneamentos
"""
from abc import ABC, abstractmethod
from datetime import datetime

from ..entities.file_scan import FileScanResult, ScanStatus


class FileScanRepository(ABC):
    """Interface para repositório de escaneamentos de arquivos"""
    
    @abstractmethod
    def save(self, scan_result: FileScanResult) -> FileScanResult:
        """Salva resultado de escaneamento"""
        pass
    
    @abstractmethod
    def find_by_id(self, scan_id: str) -> FileScanResult | None:
        """Busca escaneamento por ID"""
        pass
    
    @abstractmethod
    def find_by_hash(self, file_hash: str) -> list[FileScanResult]:
        """Busca escaneamentos por hash do arquivo"""
        pass
    
    @abstractmethod
    def find_all(
        self,
        limit: int = 100,
        offset: int = 0,
        status: ScanStatus | None = None,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
    ) -> list[FileScanResult]:
        """Busca escaneamentos com filtros"""
        pass
    
    @abstractmethod
    def find_infected(self, limit: int = 100) -> list[FileScanResult]:
        """Busca apenas arquivos infectados"""
        pass

