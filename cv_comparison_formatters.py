"""
CV Comparison Formatters - CLI and HTML output for comparisons

Provides beautiful terminal output and professional HTML reports
"""

from typing import Dict, Any, List
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.columns import Columns
from rich.text import Text
from rich.markdown import Markdown
from rich import box
import difflib
from pathlib import Path


class CLIComparisonFormatter:
    """Format comparison results for CLI display"""

    def __init__(self):
        self.console = Console()

    def display_comparison(self, comparison: Dict[str, Any]):
        """
        Display full comparison in terminal

        Args:
            comparison: Comparison result from CVComparator
        """
        # Display header
        self._display_header(comparison['metadata'])

        # Display summary statistics
        self._display_summary(comparison['summary'])

        # Display quality metrics
        self._display_quality_metrics(comparison['quality_metrics'])

        # Display detailed changes
        self._display_detailed_changes(comparison['detailed_changes'])

    def display_summary_only(self, comparison: Dict[str, Any]):
        """Display only summary statistics"""
        self._display_header(comparison['metadata'])
        self._display_summary(comparison['summary'])

    def _display_header(self, metadata: Dict[str, Any]):
        """Display comparison header"""
        self.console.print()
        self.console.print(
            Panel.fit(
                "[bold cyan]CV Comparison Report[/bold cyan]",
                border_style="cyan"
            )
        )
        self.console.print(f"[dim]Comparison ID: {metadata['comparison_id']}[/dim]")
        self.console.print(f"[dim]Generated: {metadata['timestamp']}[/dim]")
        self.console.print()

    def _display_summary(self, summary: Dict[str, Any]):
        """Display summary statistics table"""
        table = Table(title="📊 Comparison Summary", show_header=True, box=box.ROUNDED)
        table.add_column("Metric", style="cyan", width=25)
        table.add_column("Original", justify="right", style="yellow")
        table.add_column("Optimized", justify="right", style="green")
        table.add_column("Change", justify="right", style="magenta")

        # Word count
        word_change = summary['word_count_change']
        word_change_str = f"[green]+{word_change}[/green]" if word_change > 0 else f"[red]{word_change}[/red]"
        word_pct = summary['word_count_change_pct']
        word_pct_str = f"({word_pct:+.1f}%)"

        table.add_row(
            "Word Count",
            str(summary['original_word_count']),
            str(summary['optimized_word_count']),
            f"{word_change_str} {word_pct_str}"
        )

        # Skills
        skill_change = summary['skill_count_change']
        skill_change_str = f"[green]+{skill_change}[/green]" if skill_change > 0 else f"[red]{skill_change}[/red]" if skill_change < 0 else "0"

        table.add_row(
            "Total Skills",
            str(summary['original_skill_count']),
            str(summary['optimized_skill_count']),
            skill_change_str
        )

        # Sections
        sections_added = len(summary['sections_added'])
        sections_removed = len(summary['sections_removed'])
        if sections_added > 0 or sections_removed > 0:
            section_change = f"[green]+{sections_added}[/green] / [red]-{sections_removed}[/red]"
        else:
            section_change = "No change"

        table.add_row(
            "Sections",
            "-",
            "-",
            section_change
        )

        # Enhanced bullets
        bullets_enhanced = summary['bullets_enhanced']
        table.add_row(
            "Enhanced Bullets",
            "-",
            str(bullets_enhanced),
            f"[green]{bullets_enhanced} improved[/green]"
        )

        self.console.print(table)
        self.console.print()

        # Display added/removed sections
        if summary['sections_added']:
            self.console.print("[green]✓ Sections Added:[/green]", ', '.join(summary['sections_added']))
        if summary['sections_removed']:
            self.console.print("[red]✗ Sections Removed:[/red]", ', '.join(summary['sections_removed']))

        if summary['sections_added'] or summary['sections_removed']:
            self.console.print()

    def _display_quality_metrics(self, metrics: Dict[str, Any]):
        """Display quality metrics comparison"""
        if not metrics:
            return

        table = Table(title="📈 Quality Metrics", show_header=True, box=box.ROUNDED)
        table.add_column("Metric", style="cyan", width=25)
        table.add_column("Original", justify="right", style="yellow")
        table.add_column("Optimized", justify="right", style="green")
        table.add_column("Change", justify="right", style="magenta")

        # ATS Compatibility
        if 'ats_compatibility' in metrics:
            ats = metrics['ats_compatibility']
            orig_ats = ats['original']
            opt_ats = ats['optimized']
            change = opt_ats - orig_ats
            change_str = f"[green]+{change:.1f}[/green]" if change > 0 else f"[red]{change:.1f}[/red]" if change < 0 else "0"

            table.add_row(
                "ATS Compatibility",
                f"{orig_ats:.1f}/100",
                f"{opt_ats:.1f}/100",
                change_str
            )

        # Readability
        if 'readability' in metrics:
            read = metrics['readability']
            orig_read = read['original']
            opt_read = read['optimized']
            change = opt_read - orig_read
            change_str = f"[green]+{change:.1f}[/green]" if change > 0 else f"[red]{change:.1f}[/red]" if change < 0 else "0"

            table.add_row(
                "Readability Score",
                f"{orig_read:.1f}",
                f"{opt_read:.1f}",
                change_str
            )

        # Action Verb Density
        if 'action_verb_density' in metrics:
            avd = metrics['action_verb_density']
            orig_avd = avd['original']
            opt_avd = avd['optimized']
            change = opt_avd - orig_avd
            change_str = f"[green]+{change:.1f}%[/green]" if change > 0 else f"[red]{change:.1f}%[/red]" if change < 0 else "0%"

            table.add_row(
                "Action Verb Density",
                f"{orig_avd:.1f}%",
                f"{opt_avd:.1f}%",
                change_str
            )

        # Quantification Rate
        if 'quantification_rate' in metrics:
            qr = metrics['quantification_rate']
            orig_qr = qr['original']
            opt_qr = qr['optimized']
            change = opt_qr - orig_qr
            change_str = f"[green]+{change:.1f}%[/green]" if change > 0 else f"[red]{change:.1f}%[/red]" if change < 0 else "0%"

            table.add_row(
                "Quantification Rate",
                f"{orig_qr:.1f}%",
                f"{opt_qr:.1f}%",
                change_str
            )

        self.console.print(table)
        self.console.print()

    def _display_detailed_changes(self, changes: List[Dict[str, Any]]):
        """Display detailed changes"""
        if not changes:
            self.console.print("[dim]No detailed changes to display[/dim]")
            return

        self.console.print(Panel.fit("[bold]📝 Detailed Changes[/bold]", border_style="cyan"))
        self.console.print()

        for i, change in enumerate(changes[:10], 1):  # Show top 10
            self._display_change_detail(i, change)

        if len(changes) > 10:
            self.console.print(f"[dim]... and {len(changes) - 10} more changes[/dim]")
            self.console.print()

    def _display_change_detail(self, index: int, change: Dict[str, Any]):
        """Display single change detail"""
        section = change['section']
        change_type = change['change_type']

        # Color based on change type
        if change_type == 'added':
            color = "green"
            icon = "+"
        elif change_type == 'removed':
            color = "red"
            icon = "-"
        else:
            color = "yellow"
            icon = "~"

        self.console.print(f"[{color}]{icon} [{color} bold]{section.title()}[/{color} bold] ({change_type})[/{color}]")

        # Show improvements
        if change['improvements']:
            for improvement in change['improvements']:
                imp_type = improvement['type'].replace('_', ' ').title()
                detail = improvement.get('detail', improvement.get('verbs', ''))
                if detail:
                    self.console.print(f"  [cyan]✓[/cyan] {imp_type}: {detail}")
                else:
                    self.console.print(f"  [cyan]✓[/cyan] {imp_type}")

        # Show keywords added
        if change['keywords_added']:
            keywords_str = ', '.join(change['keywords_added'])
            self.console.print(f"  [magenta]🔑[/magenta] Keywords added: {keywords_str}")

        # Show similarity score
        if 'similarity_score' in change and change['similarity_score'] > 0:
            sim_pct = change['similarity_score'] * 100
            self.console.print(f"  [dim]Similarity: {sim_pct:.1f}%[/dim]")

        self.console.print()

    def display_side_by_side(
        self,
        original_content: str,
        optimized_content: str,
        section_name: str = "Full CV"
    ):
        """
        Display side-by-side comparison

        Args:
            original_content: Original text
            optimized_content: Optimized text
            section_name: Name of section being compared
        """
        # Parse sections
        orig_sections = self._parse_simple_sections(original_content)
        opt_sections = self._parse_simple_sections(optimized_content)

        all_sections = set(orig_sections.keys()) | set(opt_sections.keys())

        for section in sorted(all_sections):
            orig_text = orig_sections.get(section, "[dim]Section not present[/dim]")
            opt_text = opt_sections.get(section, "[dim]Section not present[/dim]")

            # Create panels
            orig_panel = Panel(
                orig_text[:500],  # Limit length
                title=f"[cyan]Original - {section}[/cyan]",
                border_style="cyan",
                padding=(1, 2)
            )

            opt_panel = Panel(
                opt_text[:500],
                title=f"[green]Optimized - {section}[/green]",
                border_style="green",
                padding=(1, 2)
            )

            # Display side by side
            self.console.print(Columns([orig_panel, opt_panel], equal=True))
            self.console.print()

    def _parse_simple_sections(self, content: str) -> Dict[str, str]:
        """Parse content into sections"""
        sections = {}
        current_section = "Header"
        current_content = []

        for line in content.split('\n'):
            if line.strip().startswith('#'):
                if current_content:
                    sections[current_section] = '\n'.join(current_content)
                current_section = line.strip('#').strip()
                current_content = []
            else:
                current_content.append(line)

        if current_content:
            sections[current_section] = '\n'.join(current_content)

        return sections

    def display_matrix_comparison(self, matrix: Dict[str, Any]):
        """Display multi-version comparison matrix"""
        self.console.print()
        self.console.print(
            Panel.fit(
                "[bold cyan]Multi-Version Comparison Matrix[/bold cyan]",
                border_style="cyan"
            )
        )
        self.console.print(f"[dim]Comparing {matrix['metadata']['version_count']} versions[/dim]")
        self.console.print()

        # Version summary table
        table = Table(title="Version Overview", show_header=True, box=box.ROUNDED)
        table.add_column("Index", style="cyan", width=8)
        table.add_column("Source", style="yellow", width=30)
        table.add_column("Words", justify="right", style="green")
        table.add_column("Skills", justify="right", style="green")
        table.add_column("Experiences", justify="right", style="green")

        for version in matrix['versions']:
            source_info = version['source']
            source_str = source_info.get('path', source_info.get('id', source_info.get('info', 'unknown')))

            table.add_row(
                str(version['index']),
                source_str[:30],
                str(version['word_count']),
                str(version['skill_count']),
                str(version['experience_count'])
            )

        self.console.print(table)
        self.console.print()

        # Pairwise similarity matrix
        if 'pairwise_comparisons' in matrix:
            self.console.print("[bold]Similarity Matrix[/bold]")
            for comp in matrix['pairwise_comparisons']:
                sim_pct = comp['similarity'] * 100
                v_a = comp['version_a']
                v_b = comp['version_b']

                if sim_pct > 80:
                    color = "green"
                elif sim_pct > 60:
                    color = "yellow"
                else:
                    color = "red"

                self.console.print(
                    f"  v{v_a} ↔ v{v_b}: [{color}]{sim_pct:.1f}%[/{color}] similar"
                )

            self.console.print()


class HTMLComparisonFormatter:
    """Generate HTML comparison reports"""

    def generate_report(
        self,
        comparison: Dict[str, Any],
        output_path: str,
        original_content: str = "",
        optimized_content: str = ""
    ) -> str:
        """
        Generate HTML comparison report

        Args:
            comparison: Comparison result from CVComparator
            output_path: Path to save HTML file
            original_content: Original CV content (optional, for side-by-side)
            optimized_content: Optimized CV content (optional, for side-by-side)

        Returns:
            Path to generated HTML file
        """
        html = self._generate_html(comparison, original_content, optimized_content)

        # Write to file
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html)

        return str(output_file)

    def _generate_html(
        self,
        comparison: Dict[str, Any],
        original_content: str,
        optimized_content: str
    ) -> str:
        """Generate HTML content"""
        metadata = comparison['metadata']
        summary = comparison['summary']
        metrics = comparison['quality_metrics']
        changes = comparison['detailed_changes']

        # Generate HTML
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CV Comparison Report</title>
    {self._get_css()}
</head>
<body>
    <div class="container">
        <h1>CV Comparison Report</h1>
        <div class="metadata">
            Generated: {metadata['timestamp']}<br>
            Comparison ID: {metadata['comparison_id']}
        </div>

        {self._generate_summary_html(summary)}
        {self._generate_metrics_html(metrics)}
        {self._generate_changes_html(changes)}

        {self._generate_side_by_side_html(original_content, optimized_content) if original_content and optimized_content else ''}
    </div>
</body>
</html>"""

        return html

    def _get_css(self) -> str:
        """Get CSS styles"""
        return """<style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; padding: 20px; background: #f5f5f5; }
        .container { max-width: 1400px; margin: 0 auto; background: white; padding: 30px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; margin-bottom: 10px; }
        h2 { color: #34495e; margin: 30px 0 15px 0; padding-bottom: 10px; border-bottom: 2px solid #3498db; }
        .metadata { color: #7f8c8d; margin-bottom: 30px; font-size: 14px; }

        .stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin: 20px 0; }
        .stat-card { background: #ecf0f1; padding: 20px; border-radius: 8px; text-align: center; }
        .stat-value { font-size: 32px; font-weight: bold; color: #27ae60; }
        .stat-label { color: #7f8c8d; margin-top: 5px; font-size: 14px; }
        .stat-change { font-size: 14px; margin-top: 5px; }
        .stat-change.positive { color: #27ae60; }
        .stat-change.negative { color: #e74c3c; }

        .metrics-table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        .metrics-table th, .metrics-table td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
        .metrics-table th { background: #3498db; color: white; }
        .metrics-table tr:hover { background: #f8f9fa; }

        .change-item { background: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 8px; border-left: 4px solid #3498db; }
        .change-item.added { border-left-color: #27ae60; }
        .change-item.removed { border-left-color: #e74c3c; }
        .change-item.modified { border-left-color: #f39c12; }

        .change-header { font-weight: bold; color: #2c3e50; margin-bottom: 8px; }
        .improvement { color: #27ae60; margin: 5px 0; padding-left: 20px; }
        .keyword { color: #9b59b6; margin: 5px 0; padding-left: 20px; }

        .comparison-view { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin: 30px 0; }
        .cv-panel { border: 1px solid #ddd; border-radius: 8px; padding: 20px; }
        .cv-panel h3 { color: #2c3e50; margin-bottom: 15px; }
        .cv-content { font-family: 'Courier New', monospace; font-size: 13px; line-height: 1.6; white-space: pre-wrap; }

        @media print {
            body { background: white; }
            .container { box-shadow: none; }
        }
    </style>"""

    def _generate_summary_html(self, summary: Dict[str, Any]) -> str:
        """Generate summary section HTML"""
        word_change = summary['word_count_change']
        word_class = 'positive' if word_change > 0 else 'negative' if word_change < 0 else ''

        skill_change = summary['skill_count_change']
        skill_class = 'positive' if skill_change > 0 else 'negative' if skill_change < 0 else ''

        return f"""
        <h2>Summary Statistics</h2>
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-value">{summary['optimized_word_count']}</div>
                <div class="stat-label">Words</div>
                <div class="stat-change {word_class}">{word_change:+d} ({summary['word_count_change_pct']:+.1f}%)</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{summary['optimized_skill_count']}</div>
                <div class="stat-label">Skills</div>
                <div class="stat-change {skill_class}">{skill_change:+d}</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{len(summary['sections_added'])}</div>
                <div class="stat-label">Sections Added</div>
            </div>
            <div class="stat-card">
                <div class="stat-value">{summary['bullets_enhanced']}</div>
                <div class="stat-label">Bullets Enhanced</div>
            </div>
        </div>
        """

    def _generate_metrics_html(self, metrics: Dict[str, Any]) -> str:
        """Generate metrics section HTML"""
        if not metrics:
            return ""

        rows = []

        if 'ats_compatibility' in metrics:
            ats = metrics['ats_compatibility']
            change = ats['optimized'] - ats['original']
            change_class = 'positive' if change > 0 else 'negative' if change < 0 else ''
            rows.append(f"""
                <tr>
                    <td>ATS Compatibility</td>
                    <td>{ats['original']:.1f}/100</td>
                    <td>{ats['optimized']:.1f}/100</td>
                    <td class="{change_class}">{change:+.1f}</td>
                </tr>
            """)

        if 'readability' in metrics:
            read = metrics['readability']
            change = read['optimized'] - read['original']
            change_class = 'positive' if change > 0 else 'negative' if change < 0 else ''
            rows.append(f"""
                <tr>
                    <td>Readability Score</td>
                    <td>{read['original']:.1f}</td>
                    <td>{read['optimized']:.1f}</td>
                    <td class="{change_class}">{change:+.1f}</td>
                </tr>
            """)

        if 'action_verb_density' in metrics:
            avd = metrics['action_verb_density']
            change = avd['optimized'] - avd['original']
            change_class = 'positive' if change > 0 else 'negative' if change < 0 else ''
            rows.append(f"""
                <tr>
                    <td>Action Verb Density</td>
                    <td>{avd['original']:.1f}%</td>
                    <td>{avd['optimized']:.1f}%</td>
                    <td class="{change_class}">{change:+.1f}%</td>
                </tr>
            """)

        if 'quantification_rate' in metrics:
            qr = metrics['quantification_rate']
            change = qr['optimized'] - qr['original']
            change_class = 'positive' if change > 0 else 'negative' if change < 0 else ''
            rows.append(f"""
                <tr>
                    <td>Quantification Rate</td>
                    <td>{qr['original']:.1f}%</td>
                    <td>{qr['optimized']:.1f}%</td>
                    <td class="{change_class}">{change:+.1f}%</td>
                </tr>
            """)

        return f"""
        <h2>Quality Metrics</h2>
        <table class="metrics-table">
            <thead>
                <tr>
                    <th>Metric</th>
                    <th>Original</th>
                    <th>Optimized</th>
                    <th>Change</th>
                </tr>
            </thead>
            <tbody>
                {''.join(rows)}
            </tbody>
        </table>
        """

    def _generate_changes_html(self, changes: List[Dict[str, Any]]) -> str:
        """Generate detailed changes HTML"""
        if not changes:
            return ""

        change_items = []
        for change in changes[:20]:  # Top 20
            improvements_html = ""
            if change['improvements']:
                improvements_html = "".join([
                    f"<div class='improvement'>✓ {imp['type'].replace('_', ' ').title()}: {imp.get('detail', imp.get('verbs', ''))}</div>"
                    for imp in change['improvements']
                ])

            keywords_html = ""
            if change['keywords_added']:
                keywords_html = f"<div class='keyword'>🔑 Keywords: {', '.join(change['keywords_added'])}</div>"

            change_items.append(f"""
                <div class="change-item {change['change_type']}">
                    <div class="change-header">{change['section'].title()} ({change['change_type']})</div>
                    {improvements_html}
                    {keywords_html}
                </div>
            """)

        return f"""
        <h2>Detailed Changes</h2>
        {''.join(change_items)}
        """

    def _generate_side_by_side_html(self, original: str, optimized: str) -> str:
        """Generate side-by-side comparison HTML"""
        # Escape HTML
        original_escaped = original.replace('<', '&lt;').replace('>', '&gt;')
        optimized_escaped = optimized.replace('<', '&lt;').replace('>', '&gt;')

        return f"""
        <h2>Side-by-Side Comparison</h2>
        <div class="comparison-view">
            <div class="cv-panel">
                <h3>Original CV</h3>
                <div class="cv-content">{original_escaped[:5000]}</div>
            </div>
            <div class="cv-panel">
                <h3>Optimized CV</h3>
                <div class="cv-content">{optimized_escaped[:5000]}</div>
            </div>
        </div>
        """
