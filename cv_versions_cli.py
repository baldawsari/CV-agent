#!/usr/bin/env python3
"""
CV Version Manager - Command Line Interface

Usage:
    python cv_versions_cli.py list
    python cv_versions_cli.py list --company TechCorp
    python cv_versions_cli.py show v_20251001_120000_techcorp_ml_engineer
    python cv_versions_cli.py delete v_20251001_120000_techcorp_ml_engineer
    python cv_versions_cli.py stats
    python cv_versions_cli.py export v_20251001_120000_techcorp_ml_engineer ./export_dir
    python cv_versions_cli.py compare v_001 v_002
    python cv_versions_cli.py compare original_cv.pdf v_001 --format html --output report.html
"""

import argparse
import sys
import json
from datetime import datetime
from pathlib import Path

from version_manager import CVVersionManager
from cv_comparator import CVComparator
from cv_comparison_formatters import CLIComparisonFormatter, HTMLComparisonFormatter


def cmd_list(args):
    """List CV versions"""
    vm = CVVersionManager(storage_dir=args.storage_dir)

    versions = vm.list_versions(
        company=args.company,
        role=args.role,
        limit=args.limit,
        offset=args.offset
    )

    if not versions:
        print("No versions found.")
        return

    print(f"\n{'='*80}")
    print(f"{'ID':<40} {'Company':<20} {'Role':<20}")
    print(f"{'-'*80}")

    for v in versions:
        version_id = v['version_id']
        company = v['company'] or 'N/A'
        role = v['role'] or 'N/A'
        created_at = v['created_at'][:19]  # Trim milliseconds

        print(f"{version_id:<40} {company:<20} {role:<20}")

        if args.verbose:
            print(f"  Created: {created_at}")
            print(f"  Match Score: {v['match_score'] or 'N/A'}")
            if v['notes']:
                print(f"  Notes: {v['notes'][:60]}...")
            print()

    print(f"{'='*80}")
    print(f"Total: {len(versions)} version(s)")

    if args.json:
        print("\nJSON Output:")
        print(json.dumps(versions, indent=2))


def cmd_show(args):
    """Show details of a specific version"""
    vm = CVVersionManager(storage_dir=args.storage_dir)
    version = vm.get_version(args.version_id)

    if not version:
        print(f"❌ Version not found: {args.version_id}")
        sys.exit(1)

    print(f"\n{'='*80}")
    print(f"VERSION: {version['version_id']}")
    print(f"{'='*80}\n")

    print(f"Company:       {version['company'] or 'N/A'}")
    print(f"Role:          {version['role'] or 'N/A'}")
    print(f"Created:       {version['created_at']}")
    print(f"Match Score:   {version['match_score'] or 'N/A'}")
    print(f"Template:      {version['template']}")
    print(f"Style:         {version['format_style']}")

    print(f"\nFiles:")
    print(f"  Markdown: {version['markdown_path']}")
    if version['pdf_path']:
        print(f"  PDF:      {version['pdf_path']}")
    if version['docx_path']:
        print(f"  DOCX:     {version['docx_path']}")

    if version.get('tags'):
        print(f"\nTags: {', '.join(version['tags'])}")

    if version['notes']:
        print(f"\nNotes:\n{version['notes']}")

    if args.show_jd and version['job_description']:
        print(f"\n{'='*80}")
        print("JOB DESCRIPTION:")
        print(f"{'='*80}")
        print(version['job_description'][:500])
        if len(version['job_description']) > 500:
            print("... (truncated)")

    if args.show_content and version.get('markdown_content'):
        print(f"\n{'='*80}")
        print("CV CONTENT (Markdown):")
        print(f"{'='*80}")
        print(version['markdown_content'][:1000])
        if len(version['markdown_content']) > 1000:
            print("... (truncated)")


def cmd_delete(args):
    """Delete a version"""
    vm = CVVersionManager(storage_dir=args.storage_dir)

    # Show version first
    version = vm.get_version(args.version_id)
    if not version:
        print(f"❌ Version not found: {args.version_id}")
        sys.exit(1)

    print(f"\nVersion to delete:")
    print(f"  ID:      {version['version_id']}")
    print(f"  Company: {version['company']}")
    print(f"  Role:    {version['role']}")

    if not args.yes:
        confirm = input("\nAre you sure you want to delete this version? (yes/no): ")
        if confirm.lower() != 'yes':
            print("Cancelled.")
            return

    success = vm.delete_version(args.version_id)
    if success:
        print(f"✅ Version deleted: {args.version_id}")
    else:
        print(f"❌ Failed to delete version")
        sys.exit(1)


def cmd_stats(args):
    """Show statistics"""
    vm = CVVersionManager(storage_dir=args.storage_dir)
    stats = vm.get_statistics()

    print(f"\n{'='*80}")
    print("CV VERSION STATISTICS")
    print(f"{'='*80}\n")

    print(f"Total Versions: {stats['total_versions']}")

    if stats['top_companies']:
        print(f"\nTop Companies ({len(stats['top_companies'])}):")
        for item in stats['top_companies']:
            print(f"  {item['company']:<30} {item['count']:>3} versions")

    if stats['top_roles']:
        print(f"\nTop Roles ({len(stats['top_roles'])}):")
        for item in stats['top_roles']:
            print(f"  {item['role']:<30} {item['count']:>3} versions")

    if stats['recent_versions']:
        print(f"\nRecent Versions ({len(stats['recent_versions'])}):")
        for item in stats['recent_versions']:
            created = item['created_at'][:19]
            print(f"  {created} | {item['company']} - {item['role']}")

    print(f"\n{'='*80}")

    if args.json:
        print("\nJSON Output:")
        print(json.dumps(stats, indent=2))


def cmd_export(args):
    """Export a version to directory"""
    vm = CVVersionManager(storage_dir=args.storage_dir)

    try:
        exported = vm.export_version(
            version_id=args.version_id,
            export_dir=args.export_dir,
            include_metadata=not args.no_metadata
        )

        print(f"\n✅ Version exported to: {args.export_dir}")
        print(f"\nExported files:")
        for fmt, path in exported.items():
            print(f"  {fmt.upper()}: {path}")

    except ValueError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


def cmd_compare(args):
    """Compare two CV versions"""
    vm = CVVersionManager(storage_dir=args.storage_dir)
    comparator = CVComparator(version_manager=vm)

    try:
        # Perform comparison
        comparison = comparator.compare(
            source_a=args.source_a,
            source_b=args.source_b,
            comparison_type=args.comparison_type,
            output_format='json',  # Always get JSON first
            job_description=args.job_description
        )

        # Format output based on requested format
        if args.format == 'json':
            print(json.dumps(comparison, indent=2))

        elif args.format == 'cli':
            formatter = CLIComparisonFormatter()
            if args.summary_only:
                formatter.display_summary_only(comparison)
            else:
                formatter.display_comparison(comparison)

        elif args.format == 'html':
            # Load original content for side-by-side
            original_content = ""
            optimized_content = ""

            try:
                original_content = comparator._load_cv(args.source_a)
                optimized_content = comparator._load_cv(args.source_b)
            except:
                pass

            formatter = HTMLComparisonFormatter()
            output_path = args.output or f"comparison_{comparison['metadata']['comparison_id']}.html"
            report_path = formatter.generate_report(
                comparison,
                output_path,
                original_content,
                optimized_content
            )
            print(f"\n✅ HTML report generated: {report_path}")

    except ValueError as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="CV Version Manager - Manage your CV versions",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        '--storage-dir',
        default='cv_versions',
        help='Version storage directory (default: cv_versions)'
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # List command
    list_parser = subparsers.add_parser('list', help='List CV versions')
    list_parser.add_argument('--company', help='Filter by company')
    list_parser.add_argument('--role', help='Filter by role')
    list_parser.add_argument('--limit', type=int, default=50, help='Maximum results (default: 50)')
    list_parser.add_argument('--offset', type=int, default=0, help='Offset for pagination')
    list_parser.add_argument('--verbose', '-v', action='store_true', help='Show more details')
    list_parser.add_argument('--json', action='store_true', help='Output as JSON')
    list_parser.set_defaults(func=cmd_list)

    # Show command
    show_parser = subparsers.add_parser('show', help='Show version details')
    show_parser.add_argument('version_id', help='Version ID to show')
    show_parser.add_argument('--show-jd', action='store_true', help='Show job description')
    show_parser.add_argument('--show-content', action='store_true', help='Show CV content')
    show_parser.set_defaults(func=cmd_show)

    # Delete command
    delete_parser = subparsers.add_parser('delete', help='Delete a version')
    delete_parser.add_argument('version_id', help='Version ID to delete')
    delete_parser.add_argument('--yes', '-y', action='store_true', help='Skip confirmation')
    delete_parser.set_defaults(func=cmd_delete)

    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show statistics')
    stats_parser.add_argument('--json', action='store_true', help='Output as JSON')
    stats_parser.set_defaults(func=cmd_stats)

    # Export command
    export_parser = subparsers.add_parser('export', help='Export version to directory')
    export_parser.add_argument('version_id', help='Version ID to export')
    export_parser.add_argument('export_dir', help='Target export directory')
    export_parser.add_argument('--no-metadata', action='store_true', help='Skip metadata file')
    export_parser.set_defaults(func=cmd_export)

    # Compare command
    compare_parser = subparsers.add_parser('compare', help='Compare two CV versions')
    compare_parser.add_argument('source_a', help='First CV (path or version_id)')
    compare_parser.add_argument('source_b', help='Second CV (path or version_id)')
    compare_parser.add_argument(
        '--format',
        choices=['cli', 'html', 'json'],
        default='cli',
        help='Output format (default: cli)'
    )
    compare_parser.add_argument(
        '--output',
        help='Output file path (for HTML format)'
    )
    compare_parser.add_argument(
        '--comparison-type',
        choices=['full', 'summary', 'semantic'],
        default='full',
        help='Comparison detail level (default: full)'
    )
    compare_parser.add_argument(
        '--summary-only',
        action='store_true',
        help='Show only summary (CLI format only)'
    )
    compare_parser.add_argument(
        '--job-description',
        help='Job description for keyword analysis'
    )
    compare_parser.set_defaults(func=cmd_compare)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        args.func(args)
    except KeyboardInterrupt:
        print("\n\n❌ Operation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
