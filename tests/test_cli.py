import pytest
from PIL import Image

from image_auditor.cli import main


@pytest.mark.parametrize("option", ["--min-width", "--min-height"])
@pytest.mark.parametrize("value", ["0", "-1"])
def test_cli_rejects_non_positive_minimum(monkeypatch, option, value):
    monkeypatch.setattr("sys.argv", ["image-auditor", "dataset", option, value])

    with pytest.raises(SystemExit):
        main()


def test_cli_reports_quality_warnings_separately(monkeypatch, tmp_path, capsys):
    dataset = tmp_path / "dataset"
    dataset.mkdir()
    Image.new("RGB", (100, 100)).save(dataset / "small.png")
    (dataset / "broken.png").write_bytes(b"not an image")
    output = tmp_path / "reports"
    monkeypatch.setattr(
        "sys.argv",
        ["image-auditor", str(dataset), "--output", str(output), "--min-width", "200"],
    )

    main()

    output_text = capsys.readouterr().out
    assert "Invalid_images: 1" in output_text
    assert "Valid_images: 1" in output_text
    assert "Quality_warnings: 1" in output_text
