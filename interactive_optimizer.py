"""
Interactive CV Optimizer - Guided optimization with human-in-the-loop
"""

import json
import re
from typing import Dict, List, Any, Optional
from pathlib import Path


class InteractiveCVOptimizer:
    """
    Handles interactive CV optimization workflow where users guide
    the optimization process by selecting experiences, skills, and
    providing context.
    """

    def __init__(self, agent):
        """
        Initialize interactive optimizer

        Args:
            agent: CVOptimizerAgent instance
        """
        self.agent = agent
        self.selections = {}
        self.cv_sections = {}
        self.analysis_data = {}

    def run_interactive_session(
        self,
        cv_file_path: str,
        job_description: str,
        output_file: str = "optimized_cv.md",
        export_formats: Optional[List[str]] = None,
        export_template: str = "professional"
    ) -> Dict[str, Any]:
        """
        Main interactive workflow orchestrator

        Args:
            cv_file_path: Path to CV file
            job_description: Target job description
            output_file: Output markdown file path
            export_formats: List of formats to export to
            export_template: Template for exports

        Returns:
            Dictionary with optimized CV and user selections
        """
        try:
            import questionary
            from rich.console import Console
            from rich.panel import Panel
            from rich.progress import Progress, SpinnerColumn, TextColumn
        except ImportError:
            raise ImportError(
                "Interactive mode requires additional packages. "
                "Install with: pip install questionary rich"
            )

        console = Console()

        # Step 1: Analysis
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("🔍 Analyzing your CV and job description...", total=None)

            cv_content = self.agent.extract_cv_content(cv_file_path)
            analysis = self.agent.analyze_and_optimize(cv_content, job_description)

            progress.update(task, description="✓ Analysis complete")

        # Parse CV into sections
        self.cv_sections = self._parse_cv_sections(cv_content, job_description, analysis)
        self.analysis_data = self._parse_analysis(analysis)

        # Step 2: Show summary & ask if interactive mode wanted
        if not self._ask_interactive_mode(console):
            # Fall back to automatic optimization
            console.print("\n[cyan]🤖 Running automatic optimization...[/cyan]\n")
            return self.agent.optimize_cv(
                cv_file_path=cv_file_path,
                job_description=job_description,
                output_file=output_file,
                export_formats=export_formats,
                export_template=export_template
            )

        # Step 3-7: Interactive selections
        console.print("\n[bold cyan]Let's customize your CV optimization![/bold cyan]\n")

        self.selections['experiences'] = self._select_experiences(console)
        self.selections['skills'] = self._prioritize_skills(console)
        self.selections['projects'] = self._select_projects(console)
        self.selections['notes'] = self._get_additional_context()

        # Step 8: Review
        if not self._confirm_selections(console):
            console.print("\n[yellow]Let's try again...[/yellow]\n")
            return self.run_interactive_session(
                cv_file_path, job_description, output_file,
                export_formats, export_template
            )

        # Step 9: Generate with preferences
        console.print("\n[bold green]✨ Generating optimized CV with your preferences...[/bold green]\n")

        result = self._generate_optimized_cv(
            cv_content,
            job_description,
            analysis,
            self.selections,
            output_file
        )

        # Export if requested
        if export_formats:
            console.print(f"\n[cyan]📤 Exporting to additional formats: {', '.join(export_formats)}[/cyan]\n")

            result['output_files'] = {"markdown": output_file}

            for fmt in export_formats:
                fmt = fmt.lower()
                if fmt in ["pdf", "docx"]:
                    try:
                        output_path = str(Path(output_file).with_suffix(f'.{fmt}'))
                        exported_file = self.agent.export_cv(
                            markdown_file=output_file,
                            output_format=fmt,
                            output_path=output_path,
                            template=export_template
                        )
                        result['output_files'][fmt] = exported_file
                        console.print(f"  [green]✓ {fmt.upper()} exported: {exported_file}[/green]")
                    except Exception as e:
                        console.print(f"  [red]✗ Failed to export {fmt.upper()}: {str(e)}[/red]")
                        result['output_files'][fmt] = None

        console.print(Panel(
            f"[bold green]✓ CV optimization complete![/bold green]\n\n"
            f"Output: {output_file}",
            title="Success",
            border_style="green"
        ))

        return result

    def _parse_cv_sections(
        self,
        cv_content: str,
        job_description: str,
        analysis: str
    ) -> Dict[str, Any]:
        """
        Parse CV into structured sections with relevance scoring

        Args:
            cv_content: Raw CV text
            job_description: Job description
            analysis: Analysis output

        Returns:
            Structured sections dictionary
        """
        # Use Claude to parse CV into structured sections
        parsing_prompt = f"""Analyze this CV and break it down into structured sections for interactive selection.

<cv_content>
{cv_content}
</cv_content>

<job_description>
{job_description}
</job_description>

<analysis>
{analysis}
</analysis>

Return a JSON object with this structure:
{{
  "experiences": [
    {{
      "id": "exp_1",
      "job_title": "Senior Software Engineer",
      "company": "TechCorp",
      "dates": "2020-Present",
      "duration_months": 48,
      "bullets": [
        {{
          "id": "exp_1_bullet_1",
          "text": "Led team of 5 engineers to build ML pipeline",
          "keywords": ["leadership", "ML", "pipeline"],
          "relevance_score": 0.95,
          "quantifiable": true
        }}
      ],
      "overall_relevance": 0.85
    }}
  ],
  "skills": [
    {{
      "id": "skill_1",
      "category": "Programming Languages",
      "items": ["Python", "JavaScript", "Go"],
      "relevance_score": 0.9,
      "appears_in_jd": true
    }}
  ],
  "projects": [
    {{
      "id": "proj_1",
      "name": "AI Chatbot",
      "description": "Built NLP chatbot using transformers",
      "technologies": ["Python", "Transformers", "FastAPI"],
      "relevance_score": 0.8
    }}
  ]
}}

IMPORTANT:
- Assign relevance scores (0.0-1.0) based on job description match
- Break down each experience into individual bullet points with IDs
- Group skills by category
- Mark which skills appear in the job description
- Be accurate with dates and quantifiable achievements"""

        message = self.agent.client.messages.create(
            model=self.agent.model,
            max_tokens=4000,
            messages=[{"role": "user", "content": parsing_prompt}]
        )

        response_text = message.content[0].text

        # Extract JSON from response
        try:
            # Try to find JSON in the response
            json_match = re.search(r'\{[\s\S]*\}', response_text)
            if json_match:
                sections = json.loads(json_match.group())
            else:
                sections = json.loads(response_text)

            return sections
        except json.JSONDecodeError:
            # Fallback: return minimal structure
            return {
                "experiences": [],
                "skills": [],
                "projects": []
            }

    def _parse_analysis(self, analysis: str) -> Dict[str, Any]:
        """Parse analysis JSON"""
        try:
            json_match = re.search(r'\{[\s\S]*\}', analysis)
            if json_match:
                return json.loads(json_match.group())
            return json.loads(analysis)
        except:
            return {
                "match_score": "N/A",
                "matched_skills": [],
                "missing_skills": []
            }

    def _ask_interactive_mode(self, console) -> bool:
        """Ask user if they want interactive mode"""
        import questionary
        from rich.panel import Panel

        # Display analysis summary
        console.print("\n" + "="*60)
        console.print("[bold cyan]📊 INITIAL ANALYSIS[/bold cyan]")
        console.print("="*60 + "\n")

        match_score = self.analysis_data.get('match_score', 'N/A')
        matched_skills = self.analysis_data.get('matched_skills', [])
        missing_skills = self.analysis_data.get('missing_skills', [])

        console.print(f"  [bold]Match Score:[/bold] {match_score}")
        console.print(f"  [green]✓ Matched Skills:[/green] {len(matched_skills)}")
        if matched_skills[:5]:
            console.print(f"    {', '.join(matched_skills[:5])}")

        console.print(f"  [yellow]⚠ Missing Skills:[/yellow] {len(missing_skills)}")
        if missing_skills[:5]:
            console.print(f"    {', '.join(missing_skills[:5])}")

        console.print()

        return questionary.confirm(
            "Would you like to guide the optimization interactively?\n"
            "(Otherwise, I'll optimize automatically based on the analysis)",
            default=True
        ).ask()

    def _select_experiences(self, console) -> List[Dict]:
        """Interactive experience selection"""
        import questionary

        if not self.cv_sections.get('experiences'):
            console.print("[yellow]No experiences found in CV[/yellow]\n")
            return []

        console.print("\n" + "="*60)
        console.print("[bold cyan]💼 EXPERIENCE SELECTION[/bold cyan]")
        console.print("="*60 + "\n")

        experiences = self.cv_sections['experiences']

        # Build choices with relevance scores
        choices = []
        for exp in experiences:
            relevance_bar = self._get_relevance_bar(exp.get('overall_relevance', 0.5))
            choice = questionary.Choice(
                title=(
                    f"{exp.get('job_title', 'Unknown')} at {exp.get('company', 'Unknown')} "
                    f"({exp.get('dates', 'N/A')}) {relevance_bar}"
                ),
                value=exp.get('id'),
                checked=(exp.get('overall_relevance', 0) > 0.5)
            )
            choices.append(choice)

        selected_ids = questionary.checkbox(
            "Select experiences to include (Space to toggle, Enter to confirm):",
            choices=choices
        ).ask()

        if not selected_ids:
            return []

        # For each selected, ask emphasis level and bullets
        selected_experiences = []
        for exp_id in selected_ids:
            exp = next((e for e in experiences if e.get('id') == exp_id), None)
            if not exp:
                continue

            console.print(f"\n[bold]Configuring: {exp.get('job_title')} at {exp.get('company')}[/bold]")

            # Ask emphasis level
            emphasis = questionary.select(
                f"Emphasis level?",
                choices=[
                    questionary.Choice("🔥 Maximum (featured prominently)", value="maximum"),
                    questionary.Choice("⭐ High (detailed description)", value="high"),
                    questionary.Choice("📌 Medium (standard)", value="medium"),
                    questionary.Choice("📝 Brief (one-liner)", value="brief")
                ],
                default="high" if exp.get('overall_relevance', 0) > 0.7 else "medium"
            ).ask()

            # Ask which bullets to include
            selected_bullets = []
            if emphasis != "brief" and exp.get('bullets'):
                bullet_choices = [
                    questionary.Choice(
                        title=f"{b.get('text', '')[:70]}... ({int(b.get('relevance_score', 0)*100)}% match)",
                        value=b.get('id'),
                        checked=(b.get('relevance_score', 0) > 0.5)
                    )
                    for b in exp.get('bullets', [])
                ]

                selected_bullets = questionary.checkbox(
                    f"Select bullet points:",
                    choices=bullet_choices
                ).ask() if bullet_choices else []

            selected_experiences.append({
                'experience': exp,
                'emphasis': emphasis,
                'selected_bullets': selected_bullets
            })

        return selected_experiences

    def _prioritize_skills(self, console) -> List[str]:
        """Interactive skill prioritization"""
        import questionary

        if not self.cv_sections.get('skills'):
            console.print("[yellow]No skills found in CV[/yellow]\n")
            return []

        console.print("\n" + "="*60)
        console.print("[bold cyan]🛠️  SKILLS PRIORITIZATION[/bold cyan]")
        console.print("="*60 + "\n")

        # Flatten skills and sort by relevance
        all_skills = []
        for skill_group in self.cv_sections['skills']:
            for skill in skill_group.get('items', []):
                all_skills.append({
                    'name': skill,
                    'category': skill_group.get('category', 'General'),
                    'relevance': skill_group.get('relevance_score', 0.5),
                    'in_jd': skill_group.get('appears_in_jd', False)
                })

        all_skills.sort(key=lambda x: x['relevance'], reverse=True)

        # Multi-select with pre-checked relevant skills
        choices = []
        for skill in all_skills:
            marker = "⭐" if skill['in_jd'] else "  "
            relevance_pct = int(skill['relevance'] * 100)
            choice = questionary.Choice(
                title=f"{marker} {skill['name']} ({skill['category']}) - {relevance_pct}% match",
                value=skill['name'],
                checked=(skill['relevance'] > 0.6 or skill['in_jd'])
            )
            choices.append(choice)

        selected_skills = questionary.checkbox(
            "Select skills to include (⭐ = appears in job description):",
            choices=choices
        ).ask()

        return selected_skills if selected_skills else []

    def _select_projects(self, console) -> List[str]:
        """Interactive project selection"""
        import questionary

        projects = self.cv_sections.get('projects', [])
        if not projects:
            return []

        console.print("\n" + "="*60)
        console.print("[bold cyan]🚀 PROJECTS SELECTION[/bold cyan]")
        console.print("="*60 + "\n")

        choices = [
            questionary.Choice(
                title=(
                    f"{proj.get('name', 'Unnamed')}: {proj.get('description', '')[:60]}... "
                    f"({int(proj.get('relevance_score', 0)*100)}% relevant)"
                ),
                value=proj.get('id'),
                checked=(proj.get('relevance_score', 0) > 0.6)
            )
            for proj in projects
        ]

        selected_project_ids = questionary.checkbox(
            "Select projects to include:",
            choices=choices
        ).ask()

        return selected_project_ids if selected_project_ids else []

    def _get_additional_context(self) -> str:
        """Get optional additional context from user"""
        import questionary

        add_notes = questionary.confirm(
            "\nWould you like to add any specific notes to guide the optimization?",
            default=False
        ).ask()

        if add_notes:
            notes = questionary.text(
                "Enter your notes (e.g., 'Emphasize recent ML work', 'Downplay PHP experience'):\n",
                multiline=True
            ).ask()
            return notes if notes else ""

        return ""

    def _confirm_selections(self, console) -> bool:
        """Show summary and confirm"""
        import questionary
        from rich.table import Table

        console.print("\n" + "="*60)
        console.print("[bold cyan]📋 REVIEW YOUR SELECTIONS[/bold cyan]")
        console.print("="*60 + "\n")

        # Experiences table
        exp_count = len(self.selections['experiences'])
        if exp_count > 0:
            exp_table = Table(title=f"Experiences ({exp_count})")
            exp_table.add_column("Role", style="cyan")
            exp_table.add_column("Company", style="magenta")
            exp_table.add_column("Emphasis", style="green")
            exp_table.add_column("Bullets", justify="right")

            for exp_data in self.selections['experiences']:
                exp = exp_data['experience']
                exp_table.add_row(
                    exp.get('job_title', 'Unknown'),
                    exp.get('company', 'Unknown'),
                    exp_data['emphasis'],
                    str(len(exp_data['selected_bullets']))
                )

            console.print(exp_table)
            console.print()

        # Skills
        skill_count = len(self.selections['skills'])
        console.print(f"[bold]✓ {skill_count} skill(s) selected[/bold]")
        if skill_count > 0:
            console.print(f"  Top 5: [cyan]{', '.join(self.selections['skills'][:5])}[/cyan]")
        console.print()

        # Projects
        proj_count = len(self.selections['projects'])
        console.print(f"[bold]✓ {proj_count} project(s) selected[/bold]\n")

        # Notes
        if self.selections.get('notes'):
            console.print(f"[bold]✓ Custom notes:[/bold] {self.selections['notes'][:100]}...\n")

        return questionary.confirm(
            "Proceed with these selections?",
            default=True
        ).ask()

    def _generate_optimized_cv(
        self,
        cv_content: str,
        job_description: str,
        analysis: str,
        selections: Dict,
        output_file: str
    ) -> Dict:
        """Generate CV with user preferences"""

        # Build enhanced prompt with user selections
        user_preferences = self._build_preferences_prompt(selections)

        enhanced_prompt = f"""Create an optimized CV following the user's explicit preferences.

<original_cv>
{cv_content}
</original_cv>

<job_description>
{job_description}
</job_description>

<analysis>
{analysis}
</analysis>

<user_preferences>
{user_preferences}
</user_preferences>

IMPORTANT INSTRUCTIONS:
- Respect the emphasis levels chosen by the user
- Only include experiences/projects/skills that user selected
- Use only the bullet points user approved for each experience
- Follow any custom notes provided
- Maintain authenticity - don't add information not in original CV
- Make it ATS-friendly with clear formatting and keywords
- Use strong action verbs and quantifiable achievements
- Structure with clear sections

Provide the optimized CV in clean markdown format."""

        # Call Claude with enhanced prompt
        optimized_cv = self.agent.generate_optimized_cv(
            cv_content,
            job_description,
            enhanced_prompt,
            format_style="professional"
        )

        # Save the optimized CV
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(optimized_cv)

        return {
            "original_content": cv_content,
            "analysis": analysis,
            "optimized_cv": optimized_cv,
            "user_selections": selections,
            "output_file": output_file
        }

    def _build_preferences_prompt(self, selections: Dict) -> str:
        """Convert user selections to clear instructions"""
        prompt_parts = []

        # Experiences
        if selections.get('experiences'):
            prompt_parts.append("EXPERIENCES TO INCLUDE:")
            for exp_data in selections['experiences']:
                exp = exp_data['experience']
                emphasis = exp_data['emphasis']
                bullets = exp_data['selected_bullets']

                prompt_parts.append(
                    f"- {exp.get('job_title')} at {exp.get('company')}: "
                    f"{emphasis.upper()} emphasis, "
                    f"include {len(bullets)} selected bullet points (IDs: {', '.join(bullets)})"
                )

        # Skills
        if selections.get('skills'):
            prompt_parts.append("\nSKILLS (in priority order):")
            prompt_parts.append(", ".join(selections['skills']))

        # Projects
        if selections.get('projects'):
            prompt_parts.append("\nPROJECTS TO INCLUDE:")
            prompt_parts.append(", ".join(selections['projects']))

        # Notes
        if selections.get('notes'):
            prompt_parts.append(f"\nADDITIONAL NOTES:\n{selections['notes']}")

        return "\n".join(prompt_parts)

    def _get_relevance_bar(self, score: float) -> str:
        """Generate visual relevance bar"""
        filled = int(score * 10)
        bar = "█" * filled + "░" * (10 - filled)
        return f"[{bar}] {int(score*100)}%"
