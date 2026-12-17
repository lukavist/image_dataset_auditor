from PIL import Image

from image_auditor.inspector import inspect_image
from image_auditor.quality_checks import check_minimum_dimensions


def test_too_narrow_image_gets_finding(tmp_path):
    image_path = tmp_path / "narrow.png"
    Image.new("RGB", (100, 300)).save(image_path)
    result = inspect_image(image_path)

    findings = check_minimum_dimensions(result, min_width=200, min_height=None)

    assert len(findings) == 1
    assert findings[0].rule == "minimum_dimensions"


def test_too_short_image_gets_finding(tmp_path):
    image_path = tmp_path / "short.png"
    Image.new("RGB", (300, 100)).save(image_path)
    result = inspect_image(image_path)

    findings = check_minimum_dimensions(result, min_width=None, min_height=200)

    assert len(findings) == 1
    assert findings[0].rule == "minimum_dimensions"


def test_both_dimension_failures_are_combined_and_image_stays_valid(tmp_path):
    image_path = tmp_path / "small.png"
    Image.new("RGB", (100, 120)).save(image_path)
    result = inspect_image(image_path)

    findings = check_minimum_dimensions(result, min_width=200, min_height=200)

    assert result.is_valid is True
    assert len(findings) == 1
    assert "width is 100px" in findings[0].message
    assert "height is 120px" in findings[0].message


def test_large_enough_image_has_no_finding(tmp_path):
    image_path = tmp_path / "large.png"
    Image.new("RGB", (300, 300)).save(image_path)
    result = inspect_image(image_path)

    findings = check_minimum_dimensions(result, min_width=200, min_height=200)

    assert findings == []


def test_invalid_image_is_skipped(tmp_path):
    image_path = tmp_path / "broken.png"
    image_path.write_bytes(b"not an image")
    result = inspect_image(image_path)

    findings = check_minimum_dimensions(result, min_width=200, min_height=200)

    assert findings == []


def test_no_limits_has_no_finding(tmp_path):
    image_path = tmp_path / "image.png"
    Image.new("RGB", (100, 100)).save(image_path)
    result = inspect_image(image_path)

    findings = check_minimum_dimensions(result, min_width=None, min_height=None)

    assert findings == []
