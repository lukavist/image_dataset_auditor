from pathlib import Path
from image_auditor.inspector import ImageInspectionResult, inspect_image
from image_auditor.scanner import scan_directory
from image_auditor.quality_checks import check_minimum_dimensions

def audit_dataset(directory_path: Path, 
                  min_width: int | None = None, 
                  min_height: int | None = None) -> list[ImageInspectionResult]:

    files = scan_directory(directory_path)

    results: list[ImageInspectionResult] = []

    for file in files:
        result = inspect_image(file['file_path'])
        if min_width is not None or min_height is not None:
            result.findings.extend(check_minimum_dimensions(result, min_width, min_height))
        results.append(result)

    return results
