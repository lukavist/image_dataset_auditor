from image_auditor.models import QualityFinding, ImageInspectionResult

def check_minimum_dimensions(result: ImageInspectionResult,
                            min_width: int | None,
                            min_height: int | None) -> list[QualityFinding]:

    
    if min_width is None and min_height is None:
        return []

    if not result.is_valid or result.width is None or result.height is None:
        return []

    failures = []

    if min_width is not None and result.width < min_width:
        failures.append(f"width is {result.width}px; minimum required is {min_width}px")

    if min_height is not None and result.height < min_height:
        failures.append(f"height is {result.height}px; minimum required is {min_height}px")

    if not failures:
        return []

    return [
        QualityFinding(
            rule="minimum_dimensions",
            severity="warning",
            message="; ".join(failures)
        )
    ]