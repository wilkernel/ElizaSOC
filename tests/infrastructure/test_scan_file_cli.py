"""Testes do comando src.presentation.cli.scan_file."""
import json
from unittest.mock import MagicMock, patch

from src.presentation.cli import scan_file as cli


def test_prints_json_for_scanned_file(capsys, tmp_path):
    target = tmp_path / "amostra.bin"
    target.write_bytes(b"conteudo")
    fake = MagicMock(
        filepath=str(target), filename="amostra.bin", threat_name=None, file_size=8,
        file_hash="h", scanner="ClamAV", quarantined=False,
    )
    fake.is_infected.return_value = False
    fake.scan_time.isoformat.return_value = "2025-01-01T00:00:00"

    with patch.object(cli, "ScanFileUseCase") as use_case_cls:
        use_case_cls.return_value.execute.return_value = fake
        assert cli.main([str(target), "--no-quarantine"]) == 0
        use_case_cls.return_value.execute.assert_called_once_with(str(target), quarantine=False)

    out = json.loads(capsys.readouterr().out)
    assert out["infected"] is False
    assert out["filename"] == "amostra.bin"


def test_filename_with_quotes_is_passed_verbatim(capsys):
    malicious = "x'); import os; os.system('id'); ('"
    with patch.object(cli, "ScanFileUseCase") as use_case_cls:
        use_case_cls.return_value.execute.side_effect = FileNotFoundError("não existe")
        assert cli.main([malicious]) == 2
        use_case_cls.return_value.execute.assert_called_once_with(malicious, quarantine=True)
    assert "error" in json.loads(capsys.readouterr().out)
