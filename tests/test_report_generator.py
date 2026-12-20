import csv
import json
from PIL import Image   
from image_auditor.models import ImageInspectionResult
from image_auditor.report_generator import generate_report, save_json_report, save_csv_report
from image_auditor.statistics_calculator import calculate_statistics
from image_auditor.auditor_pipeline import auditor_pipeline
import image_auditor.auditor as auditor_module


def test_report_generator(tmp_path):
    results = []

    valid_paths = []
    for i in range(2):
        im = Image.new('RGB', (60, 80))
        file_path = tmp_path / f'image_{i}.png'
        im.save(file_path)
        valid_paths.append(file_path)

        results.append(
            ImageInspectionResult(
                file_path=file_path,
                file_name=file_path.name,
                image_format='PNG',
                width=im.width,
                height=im.height,
                is_valid=True,
                error=None
            )
        )

    bad_path = tmp_path / 'broken.txt'
    bad_path.write_text('not an image')
    results.append(
        ImageInspectionResult(
            file_path=bad_path,
            file_name=bad_path.name,
            image_format=None,
            width=None,
            height=None,
            is_valid=False,
            error='Invalid Image'
        )
    )

    # identical images saved above form one duplicate group
    duplicates = [valid_paths]
    statistics = calculate_statistics(results, duplicates)

    report = generate_report(results, duplicates, statistics)

    assert set(report.keys()) == {'summary', 'files', 'duplicates'}
    assert report['summary'] == statistics

    assert len(report['files']) == 3
    expected_keys = {'file_name', 'file_path', 'format', 'width', 'height', 'is_valid', 'error', 'finding_count', 'findings'}
    for entry in report['files']:
        assert set(entry.keys()) == expected_keys
        assert entry['findings'] == []
        assert entry['finding_count'] == 0

    first = report['files'][0]
    assert first['file_name'] == 'image_0.png'
    assert first['file_path'] == str(valid_paths[0])
    assert first['format'] == 'PNG'
    assert first['width'] == 60
    assert first['height'] == 80
    assert first['is_valid'] is True
    assert first['error'] is None

    invalid = report['files'][2]
    assert invalid['file_name'] == 'broken.txt'
    assert invalid['format'] is None
    assert invalid['width'] is None
    assert invalid['height'] is None
    assert invalid['is_valid'] is False
    assert invalid['error'] == 'Invalid Image'

    assert report['duplicates'] == [[str(p) for p in valid_paths]]


def test_empty_report(tmp_path):
    report = generate_report([], [], {})
    assert report['files'] == []
    assert report['duplicates'] == []
    assert report['summary'] == {}


def test_json_report(tmp_path):
    img_path = tmp_path / 'image.png'
    Image.new('RGB', (20, 30)).save(img_path)
    duplicate_path = tmp_path / 'image_copy.png'
    duplicate_path.write_bytes(img_path.read_bytes())
    bad_path = tmp_path / 'broken.txt'
    bad_path.write_text('not an image')

    results = [
        ImageInspectionResult(img_path, img_path.name, 'PNG', 20, 30, True, None),
        ImageInspectionResult(bad_path, bad_path.name, None, None, None, False, 'Invalid Image'),
    ]
    duplicates = [[img_path, duplicate_path]]
    statistics = calculate_statistics(results, duplicates)

    report = generate_report(results, duplicates, statistics)

    report_path = tmp_path / 'report.json'
    save_json_report(report, report_path)

    with open(report_path, encoding='utf-8') as f:
        loaded = json.load(f)

    assert report_path.exists()
    assert loaded == report


def test_pipeline_writes_findings_to_json(tmp_path):
    dataset_path = tmp_path / 'dataset'
    dataset_path.mkdir()
    Image.new('RGB', (100, 100)).save(dataset_path / 'small.png')
    output_path = tmp_path / 'reports'

    auditor_pipeline(dataset_path, output_path, min_width=200, min_height=200)

    with open(output_path / 'report.json', encoding='utf-8') as f:
        report = json.load(f)

    finding = report['files'][0]['findings'][0]
    assert finding['rule'] == 'minimum_dimensions'
    assert finding['severity'] == 'warning'
    assert report['summary']['valid_images'] == 1
    assert report['summary']['invalid_images'] == 0
    assert report['summary']['quality_warnings'] == 1


def test_csv_report(tmp_path):
    img_path = tmp_path / 'image.png'
    Image.new('RGB', (20, 30)).save(img_path)
    bad_path = tmp_path / 'broken.txt'
    bad_path.write_text('not an image')

    results = [
        ImageInspectionResult(img_path, img_path.name, 'PNG', 20, 30, True, None),
        ImageInspectionResult(bad_path, bad_path.name, None, None, None, False, 'Invalid Image'),
    ]
    statistics = calculate_statistics(results, [])
    report = generate_report(results, [], statistics)

    report_path = tmp_path / 'report.csv'
    save_csv_report(report, report_path)

    assert report_path.exists()

    with open(report_path, encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        header = reader.fieldnames

    assert header == ['file_name', 'file_path', 'format', 'width', 'height', 'is_valid', 'error', 'finding_count', 'findings']
    assert len(rows) == 2

    assert rows[0] == {
        'file_name': 'image.png',
        'file_path': str(img_path),
        'format': 'PNG',
        'width': '20',
        'height': '30',
        'is_valid': 'True',
        'error': '',
        'finding_count': '0',
        'findings': '[]'
    }
    assert rows[1] == {
        'file_name': 'broken.txt',
        'file_path': str(bad_path),
        'format': '',
        'width': '',
        'height': '',
        'is_valid': 'False',
        'error': 'Invalid Image',
        'finding_count': '0',
        'findings': '[]'
    }


def test_csv_serializes_findings_as_json(tmp_path):
    image_path = tmp_path / 'small.png'
    Image.new('RGB', (100, 100)).save(image_path)
    output_path = tmp_path / 'report.csv'

    report = auditor_pipeline(
        image_path.parent,
        tmp_path / 'reports',
        min_width=200,
    )
    save_csv_report(report, output_path)

    with open(output_path, encoding='utf-8', newline='') as report_file:
        row = next(csv.DictReader(report_file))

    assert row['finding_count'] == '1'
    assert json.loads(row['findings']) == report['files'][0]['findings']


def test_pipeline_reports_file_that_disappears_during_inspection(tmp_path, monkeypatch):
    dataset_path = tmp_path / 'dataset'
    dataset_path.mkdir()
    disappearing_path = dataset_path / 'disappearing.png'
    remaining_path = dataset_path / 'remaining.png'
    Image.new('RGB', (100, 100)).save(disappearing_path)
    Image.new('RGB', (100, 100)).save(remaining_path)
    remaining_size = remaining_path.stat().st_size
    original_inspect_image = auditor_module.inspect_image

    def inspect_with_disappearance(file_path):
        if file_path == disappearing_path:
            file_path.unlink()
            raise FileNotFoundError(str(file_path))
        return original_inspect_image(file_path)

    monkeypatch.setattr(auditor_module, 'inspect_image', inspect_with_disappearance)

    report = auditor_pipeline(dataset_path, tmp_path / 'reports')
    results_by_name = {result['file_name']: result for result in report['files']}

    assert report['summary']['total_files'] == 2
    assert report['summary']['invalid_images'] == 1
    assert report['summary']['valid_images'] == 1
    assert report['summary']['total_size_mb'] == remaining_size / (1024 ** 2)
    assert results_by_name['disappearing.png']['is_valid'] is False
    assert results_by_name['remaining.png']['is_valid'] is True
