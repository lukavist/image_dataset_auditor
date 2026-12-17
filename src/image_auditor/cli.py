from pathlib import Path
import argparse
from image_auditor.auditor_pipeline import auditor_pipeline


def positive_int(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit an image dataset and report quality findings.",
        epilog="Example: image-auditor ./dataset --min-width 256 --min-height 256",
    )
    parser.add_argument("input", help="Path to input dataset")
    parser.add_argument("--output", help="Path to output", default="./reports")
    parser.add_argument("--min-width", type=positive_int, help="Minimum image width in pixels")
    parser.add_argument("--min-height", type=positive_int, help="Minimum image height in pixels")

    args = parser.parse_args()
    input_path = Path(args.input)
    output_path = Path(args.output)
    try:
        report = auditor_pipeline(input_path, output_path,
                                  min_width=args.min_width,
                                  min_height=args.min_height)
    except (FileNotFoundError, NotADirectoryError) as e:
        parser.error(str(e))
    
    print(f"Total_files: {report['summary'].get('total_files')}")

    print(f"Invalid_images: {report['summary'].get('invalid_images')}")

    print(f"Valid_images: {report['summary'].get('valid_images')}")
    print(f"Quality_warnings: {report['summary'].get('quality_warnings', 0)}")

    print(f"Report saved to: {output_path}")


if __name__ == "__main__":
    main()
