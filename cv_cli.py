#!/usr/bin/env python3
"""
CV Optimizer Agent - Command Line Interface

Usage:
    python cv_cli.py cv.pdf job_description.txt
    python cv_cli.py cv.pdf job_description.txt --interactive
    python cv_cli.py cv.pdf job_description.txt -i --format pdf --template modern
"""

# CRITICAL: Set library paths before any other imports (required for PDF export on macOS)
import os
import sys

# Configure dynamic library paths for macOS
if sys.platform == 'darwin':  # macOS
    homebrew_lib = '/opt/homebrew/lib'
    if os.path.exists(homebrew_lib):
        # Set DYLD_LIBRARY_PATH for finding system libraries
        current_dyld = os.environ.get('DYLD_LIBRARY_PATH', '')
        os.environ['DYLD_LIBRARY_PATH'] = f"{homebrew_lib}:{current_dyld}" if current_dyld else homebrew_lib

        # Also set other library-related environment variables
        os.environ['PKG_CONFIG_PATH'] = f"{homebrew_lib}/pkgconfig"

        # Tell cairocffi where to find cairo/glib libraries explicitly
        os.environ['CAIRO'] = f"{homebrew_lib}/libcairo.2.dylib"
        os.environ['PANGOCAIRO'] = f"{homebrew_lib}/libpangocairo-1.0.0.dylib"

import argparse
from pathlib import Path

from cv_optimizer_agent import CVOptimizerAgent
from interactive_optimizer import InteractiveCVOptimizer


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="CV Optimizer Agent - Optimize your CV for specific job descriptions",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Automatic optimization (markdown output)
  python cv_cli.py my_cv.pdf job.txt

  # Interactive mode
  python cv_cli.py my_cv.pdf job.txt --interactive

  # With PDF export
  python cv_cli.py my_cv.pdf job.txt -i --format pdf

  # With multiple formats and custom template
  python cv_cli.py my_cv.pdf job.txt -i --format pdf docx --template modern

  # Batch processing (multiple jobs)
  python cv_cli.py my_cv.pdf jobs/*.txt --batch

For more information, visit: https://github.com/your-repo/cv-optimizer
        """
    )

    # Required arguments
    parser.add_argument(
        "cv_file",
        help="Path to CV file (PDF, DOCX, or TXT)"
    )

    parser.add_argument(
        "job_description",
        help="Path to job description file (.txt, .md) or direct text"
    )

    # Optional arguments
    parser.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Run in interactive mode (guide the optimization process)"
    )

    parser.add_argument(
        "--output", "-o",
        help="Output file path (default: optimized_cv.md)"
    )

    parser.add_argument(
        "--format", "-f",
        nargs='+',
        choices=['markdown', 'pdf', 'docx'],
        default=['markdown'],
        help="Output format(s) (default: markdown)"
    )

    parser.add_argument(
        "--template", "-t",
        choices=['professional', 'modern', 'technical', 'minimal'],
        default='professional',
        help="Template for PDF/DOCX export (default: professional)"
    )

    parser.add_argument(
        "--style",
        choices=['professional', 'modern', 'technical'],
        default='professional',
        help="CV writing style (default: professional)"
    )

    parser.add_argument(
        "--batch", "-b",
        action="store_true",
        help="Batch mode - optimize for multiple job descriptions"
    )

    parser.add_argument(
        "--rate-limit",
        type=float,
        default=2.0,
        help="Rate limit delay between API calls in batch mode (default: 2.0 seconds)"
    )

    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output"
    )

    parser.add_argument(
        "--version", "-v",
        action="version",
        version="CV Optimizer Agent v0.4.0"
    )

    args = parser.parse_args()

    # Validate CV file exists
    cv_path = Path(args.cv_file)
    if not cv_path.exists():
        print(f"❌ Error: CV file not found: {args.cv_file}")
        sys.exit(1)

    # Read job description
    jd_path = Path(args.job_description)
    if jd_path.exists() and jd_path.suffix in ['.txt', '.md']:
        try:
            with open(jd_path, 'r', encoding='utf-8') as f:
                job_desc = f.read()
        except Exception as e:
            print(f"❌ Error reading job description file: {e}")
            sys.exit(1)
    else:
        # Assume it's direct text
        job_desc = args.job_description

    # Determine output file and formats
    # IMPORTANT: The base output must always be markdown, then we export to other formats
    inferred_format = None

    if args.output:
        output_file = args.output
        # If user specified non-markdown extension, infer the desired format
        output_path = Path(output_file)
        if output_path.suffix.lower() in ['.pdf', '.docx']:
            inferred_format = output_path.suffix.lower()[1:]  # Remove the dot
            # Use markdown as base file
            output_file = str(output_path.with_suffix('.md'))
            print(f"ℹ️  Creating '{output_file}' (markdown), then exporting to '{args.output}'")
        elif output_path.suffix.lower() not in ['.md', '.markdown', '.txt', '']:
            # Unknown extension - default to markdown
            output_file = str(output_path.with_suffix('.md'))
            print(f"ℹ️  Unknown extension '{output_path.suffix}', using markdown: '{output_file}'")
    else:
        output_file = "optimized_cv.md"

    # Prepare export formats
    # Include format from --format flag AND inferred format from --output extension
    export_formats = []

    # Add formats from --format flag (excluding markdown)
    if args.format and len(args.format) > 0:
        export_formats.extend([f for f in args.format if f != 'markdown'])

    # Add inferred format from output filename if not already included
    if inferred_format and inferred_format not in export_formats:
        export_formats.append(inferred_format)

    # Use None if no exports needed
    export_formats = export_formats if export_formats else None

    try:
        # Initialize agent
        print("🚀 Initializing CV Optimizer Agent...\n")
        agent = CVOptimizerAgent()

        # Run interactive or automatic
        if args.interactive:
            print("📝 Starting interactive mode...\n")
            interactive = InteractiveCVOptimizer(agent)
            result = interactive.run_interactive_session(
                cv_file_path=str(cv_path),
                job_description=job_desc,
                output_file=output_file,
                export_formats=export_formats,
                export_template=args.template
            )
        else:
            print("🤖 Running automatic optimization...\n")
            result = agent.optimize_cv(
                cv_file_path=str(cv_path),
                job_description=job_desc,
                format_style=args.style,
                output_file=output_file,
                export_formats=export_formats,
                export_template=args.template
            )

        # Print success message
        print("\n" + "="*60)
        print("✅ CV OPTIMIZATION COMPLETE!")
        print("="*60)

        if 'output_files' in result:
            for fmt, path in result['output_files'].items():
                if path:
                    print(f"  📄 {fmt.upper()}: {path}")
        elif 'output_file' in result:
            print(f"  📄 Output: {result['output_file']}")

        print("="*60 + "\n")

    except KeyboardInterrupt:
        print("\n\n❌ Operation cancelled by user")
        sys.exit(1)
    except ImportError as e:
        print(f"\n❌ Missing required package: {e}")
        print("\nInstall required packages:")
        if args.interactive:
            print("  pip install anthropic questionary rich")
        else:
            print("  pip install anthropic")
        if export_formats:
            print("  pip install weasyprint markdown2 pypandoc python-docx")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
