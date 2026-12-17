
from pathlib import Path
import json
from image_auditor.models import ImageInspectionResult
import csv

def generate_report(results: list[ImageInspectionResult], duplicates: list[list[Path]], statistics: dict) -> dict:

    final_report = {}

    final_report['summary'] = statistics

    final_report['files'] = []
    final_report['duplicates'] = []

    for res in results:
        final_report['files'].append(
            {
                'file_name': res.file_name,
                'file_path': str(res.file_path),
                'format': res.image_format,
                'width': res.width,
                'height': res.height,
                'is_valid': res.is_valid,
                'error': res.error,
                'finding_count': len(res.findings),
                'findings': [
                    {
                        "rule": finding.rule,
                        "severity": finding.severity,
                        "message": finding.message
                    } for finding in res.findings
                ]
            }
        )

    for dup in duplicates:
        final_report['duplicates'].append([str(path) for path in dup])

    return final_report


def save_json_report(report: dict, output_path: Path) -> None:
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)


def save_csv_report(report: dict, output_path: Path) -> None:
    fieldnames = [
        'file_name',
        'file_path',
        'format',
        'width',
        'height',
        'is_valid',
        'error',
        'finding_count',
        'findings'
    ]
    
    with open(output_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        rows = []
        for file_entry in report['files']:
            row = dict(file_entry)
            findings = row.get('findings', [])
            row.setdefault('finding_count', len(findings))
            row['findings'] = json.dumps(findings, ensure_ascii=False, separators=(',', ':'))
            rows.append(row)
        writer.writerows(rows)
