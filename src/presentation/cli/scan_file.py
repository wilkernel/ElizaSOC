"""
Escaneia um arquivo com o ClamAV e imprime o resultado em JSON.

Uso:
    python -m src.presentation.cli.scan_file <arquivo> [--no-quarantine]

Substitui o antigo wrapper clamav_scanner.py da raiz. Recebe o caminho como
argumento, então nomes de arquivo nunca são interpretados como código.
"""
import argparse
import json
import sys

from src.application.use_cases.scan_file_use_case import ScanFileUseCase
from src.infrastructure.repositories.in_memory_file_scan_repository import InMemoryFileScanRepository
from src.infrastructure.scanners.clamav_scanner import ClamAVScanner


def scan(filepath: str, quarantine: bool = True) -> dict:
    use_case = ScanFileUseCase(ClamAVScanner(), InMemoryFileScanRepository())
    result = use_case.execute(filepath, quarantine=quarantine)
    return {
        "filepath": result.filepath,
        "filename": result.filename,
        "infected": result.is_infected(),
        "virus_name": result.threat_name,
        "file_size": result.file_size,
        "file_hash": result.file_hash,
        "scan_time": result.scan_time.isoformat(),
        "scanner": result.scanner,
        "quarantined": result.quarantined,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("filepath")
    parser.add_argument("--no-quarantine", action="store_true", help="não move arquivos infectados")
    args = parser.parse_args(argv)

    try:
        print(json.dumps(scan(args.filepath, quarantine=not args.no_quarantine)))
    except FileNotFoundError as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
