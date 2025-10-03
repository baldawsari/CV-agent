# CRITICAL: Configure library paths for macOS PDF export BEFORE other imports
import os
import sys

# Set up dynamic library paths for macOS
if sys.platform == 'darwin':
    homebrew_lib = '/opt/homebrew/lib'
    if os.path.exists(homebrew_lib):
        current_dyld = os.environ.get('DYLD_LIBRARY_PATH', '')
        os.environ['DYLD_LIBRARY_PATH'] = f"{homebrew_lib}:{current_dyld}" if current_dyld else homebrew_lib
        os.environ['PKG_CONFIG_PATH'] = f"{homebrew_lib}/pkgconfig"

import anthropic
import base64
import time
import json
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

class CVOptimizerAgent:
    """
    An intelligent agent that optimizes and tailors CVs to specific job descriptions
    using Claude's advanced language understanding capabilities.
    """
    
    def __init__(self, api_key: str = None, enable_versioning: bool = False, version_storage_dir: str = "cv_versions"):
        """
        Initialize the CV Optimizer Agent

        Args:
            api_key: Anthropic API key (or set ANTHROPIC_API_KEY env variable)
            enable_versioning: Enable automatic version tracking (default: False)
            version_storage_dir: Directory for version storage (default: cv_versions)
        """
        self.client = anthropic.Anthropic(api_key=api_key or os.environ.get("ANTHROPIC_API_KEY"))
        self.model = "claude-sonnet-4-20250514"

        # Version tracking
        self.enable_versioning = enable_versioning
        self.version_manager = None
        if enable_versioning:
            from version_manager import CVVersionManager
            self.version_manager = CVVersionManager(storage_dir=version_storage_dir)

    def _sanitize_filename(self, text: str) -> str:
        """
        Sanitize text for safe filename usage

        Args:
            text: Text to sanitize

        Returns:
            Sanitized filename-safe string
        """
        # Remove or replace unsafe characters
        text = re.sub(r'[^\w\s-]', '', text)
        # Replace spaces and multiple hyphens with single underscore
        text = re.sub(r'[-\s]+', '_', text)
        # Convert to lowercase and trim
        text = text.lower().strip('_')
        # Limit length
        return text[:100]

    def _extract_match_score(self, analysis_text: str) -> str:
        """
        Extract match score from analysis JSON

        Args:
            analysis_text: Analysis response text

        Returns:
            Match score string (e.g., "8/10")
        """
        try:
            # Try to parse as JSON
            analysis_json = json.loads(analysis_text)
            return analysis_json.get("match_score", "N/A")
        except:
            # Fallback: regex search for X/10 pattern
            match = re.search(r'(\d+/10)', analysis_text)
            return match.group(1) if match else "N/A"
    
    def read_file(self, file_path: str) -> tuple[bytes, str]:
        """Read file and determine media type"""
        path = Path(file_path)
        suffix = path.suffix.lower()
        
        with open(file_path, 'rb') as f:
            content = f.read()
        
        media_type_map = {
            '.pdf': 'application/pdf',
            '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            '.txt': 'text/plain'
        }
        
        media_type = media_type_map.get(suffix, 'application/octet-stream')
        return content, media_type
    
    def extract_cv_content(self, cv_file_path: str) -> str:
        """
        Extract content from CV file (supports PDF, DOCX, TXT)
        
        Args:
            cv_file_path: Path to the CV file
            
        Returns:
            Extracted text content from the CV
        """
        content, media_type = self.read_file(cv_file_path)
        
        # For PDF and DOCX, use Claude's document understanding
        if media_type in ['application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']:
            base64_content = base64.b64encode(content).decode('utf-8')
            
            message = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "document",
                                "source": {
                                    "type": "base64",
                                    "media_type": media_type,
                                    "data": base64_content
                                }
                            },
                            {
                                "type": "text",
                                "text": "Extract all text content from this CV/resume document. Preserve the structure and all information including name, contact details, summary, skills, education, work experience, projects, certifications, and any other sections."
                            }
                        ]
                    }
                ]
            )
            return message.content[0].text
        else:
            # For text files, decode directly
            return content.decode('utf-8')
    
    def analyze_and_optimize(self, cv_content: str, job_description: str) -> dict:
        """
        Analyze CV against job description and provide optimization strategy
        
        Args:
            cv_content: Extracted CV text
            job_description: Target job description
            
        Returns:
            Dictionary with analysis and optimization plan
        """
        analysis_prompt = f"""You are an expert CV/resume optimization consultant with deep knowledge of ATS systems and recruitment practices.

Analyze the following CV against the target job description and provide a comprehensive optimization strategy.

<cv_content>
{cv_content}
</cv_content>

<job_description>
{job_description}
</job_description>

Provide your analysis in the following JSON structure:
{{
    "match_score": "X/10 - brief explanation",
    "key_requirements": ["list of key requirements from job description"],
    "matched_skills": ["skills from CV that match job requirements"],
    "missing_skills": ["important skills/keywords missing from CV"],
    "optimization_strategy": {{
        "professional_summary": "tailored summary recommendations",
        "skills_section": ["recommended skills to highlight/add"],
        "experience_focus": ["which experiences to emphasize and how"],
        "keywords_to_add": ["ATS-friendly keywords to incorporate"],
        "sections_to_enhance": ["which sections need more detail"]
    }},
    "recommendations": ["specific actionable recommendations"]
}}"""

        message = self.client.messages.create(
            model=self.model,
            max_tokens=3000,
            messages=[{"role": "user", "content": analysis_prompt}]
        )
        
        return message.content[0].text
    
    def generate_optimized_cv(self, cv_content: str, job_description: str, 
                            analysis: str, format_style: str = "professional") -> str:
        """
        Generate the optimized CV tailored to the job description
        
        Args:
            cv_content: Original CV content
            job_description: Target job description
            analysis: Analysis from previous step
            format_style: CV style (professional, modern, technical)
            
        Returns:
            Optimized CV in markdown format
        """
        optimization_prompt = f"""You are an expert CV writer. Create a highly optimized, professional CV tailored specifically to the target job description.

<original_cv>
{cv_content}
</original_cv>

<job_description>
{job_description}
</job_description>

<analysis_and_strategy>
{analysis}
</analysis_and_strategy>

Create an optimized CV that:
1. Maintains all truthful information from the original CV
2. Restructures and rephrases content to align with the job requirements
3. Incorporates relevant keywords for ATS optimization
4. Highlights the most relevant skills, experiences, and achievements
5. Uses strong action verbs and quantifiable achievements
6. Follows a {format_style} format style
7. Is well-structured with clear sections

Structure the CV with these sections:
- Professional Summary (3-4 impactful lines tailored to the role)
- Core Skills/Technical Skills (keywords optimized)
- Professional Experience (emphasize relevant achievements)
- Education
- Projects (if applicable and relevant)
- Certifications (if applicable)
- Additional Sections (if relevant)

IMPORTANT: 
- Only include information that was in the original CV (don't fabricate)
- Reframe experiences to highlight relevant aspects for this role
- Use industry-standard terminology from the job description
- Make it ATS-friendly with clear formatting and keywords

Provide the optimized CV in clean markdown format."""

        message = self.client.messages.create(
            model=self.model,
            max_tokens=8000,
            messages=[{"role": "user", "content": optimization_prompt}]
        )
        
        return message.content[0].text
    
    def optimize_cv(
        self,
        cv_file_path: str,
        job_description: str,
        format_style: str = "professional",
        output_file: str = "optimized_cv.md",
        export_formats: Optional[List[str]] = None,
        export_template: str = "professional",
        company: Optional[str] = None,
        role: Optional[str] = None,
        save_version: Optional[bool] = None,
        version_notes: Optional[str] = None
    ) -> dict:
        """
        Complete CV optimization pipeline with optional export to PDF/DOCX

        Args:
            cv_file_path: Path to CV file (PDF, DOCX, or TXT)
            job_description: Target job description text
            format_style: Style of the output CV
            output_file: Path for the output markdown CV
            export_formats: List of formats to export to (e.g., ["pdf", "docx"])
            export_template: Template to use for PDF/DOCX export
            company: Company name (for version tracking)
            role: Role/position (for version tracking)
            save_version: Save this CV as a version (overrides enable_versioning)
            version_notes: Notes for this version

        Returns:
            Dictionary containing analysis, optimized CV, and paths to all output files
        """
        print("🔍 Step 1: Extracting CV content...")
        cv_content = self.extract_cv_content(cv_file_path)
        print(f"✅ Extracted {len(cv_content)} characters from CV\n")

        print("🧠 Step 2: Analyzing CV against job description...")
        analysis = self.analyze_and_optimize(cv_content, job_description)
        print("✅ Analysis complete\n")
        print("📊 Analysis Results:")
        print(analysis)
        print("\n" + "="*60 + "\n")

        print("✨ Step 3: Generating optimized CV...")
        optimized_cv = self.generate_optimized_cv(
            cv_content,
            job_description,
            analysis,
            format_style
        )
        print("✅ Optimization complete\n")

        # Save the optimized CV (markdown)
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(optimized_cv)
        print(f"💾 Optimized CV saved to: {output_file}")

        result = {
            "original_content": cv_content,
            "analysis": analysis,
            "optimized_cv": optimized_cv,
            "output_files": {
                "markdown": output_file
            }
        }

        # Export to additional formats if requested
        if export_formats:
            print(f"\n📤 Exporting to additional formats: {', '.join(export_formats)}")

            for fmt in export_formats:
                fmt = fmt.lower()
                if fmt in ["pdf", "docx"]:
                    try:
                        output_path = str(Path(output_file).with_suffix(f'.{fmt}'))
                        exported_file = self.export_cv(
                            markdown_file=output_file,
                            output_format=fmt,
                            output_path=output_path,
                            template=export_template
                        )
                        result["output_files"][fmt] = exported_file
                        print(f"  ✅ {fmt.upper()} exported: {exported_file}")
                    except Exception as e:
                        print(f"  ❌ Failed to export {fmt.upper()}: {str(e)}")
                        result["output_files"][fmt] = None
                else:
                    print(f"  ⚠️  Unsupported format: {fmt}")

        # Save version if enabled
        should_save_version = save_version if save_version is not None else self.enable_versioning
        if should_save_version and self.version_manager and company and role:
            print("\n💾 Saving version...")

            # Extract match score from analysis
            match_score = self._extract_match_score(analysis)

            # Save version
            version_id = self.version_manager.save_version(
                markdown_content=optimized_cv,
                company=company,
                role=role,
                job_description=job_description,
                match_score=match_score,
                optimization_strategy=format_style,
                template=export_template,
                format_style=format_style,
                pdf_path=result["output_files"].get("pdf"),
                docx_path=result["output_files"].get("docx"),
                notes=version_notes
            )

            result["version_id"] = version_id
            print(f"✅ Version saved: {version_id}\n")

        return result

    def optimize_cv_batch(
        self,
        cv_file_path: str,
        job_descriptions: List[Dict[str, str]],
        output_dir: str = "output",
        rate_limit_delay: float = 2.0,
        max_retries: int = 3,
        format_style: str = "professional",
        export_formats: Optional[List[str]] = None,
        export_template: str = "professional"
    ) -> Dict[str, Any]:
        """
        Optimize a single CV for multiple job descriptions in batch with optional export.

        Args:
            cv_file_path: Path to CV file (PDF, DOCX, or TXT)
            job_descriptions: List of dicts with keys: 'title', 'description', 'company' (optional)
            output_dir: Base directory for batch outputs
            rate_limit_delay: Seconds to wait between API calls (default: 2.0)
            max_retries: Maximum retry attempts for failed API calls (default: 3)
            format_style: Style of output CVs (default: "professional")
            export_formats: List of formats to export to (e.g., ["pdf", "docx"])
            export_template: Template to use for PDF/DOCX export

        Returns:
            Dictionary with batch results and summary

        Example:
            jobs = [
                {"title": "Senior SWE", "company": "ACME", "description": "..."},
                {"title": "ML Engineer", "description": "..."}
            ]
            result = agent.optimize_cv_batch(
                cv_file_path="cv.pdf",
                job_descriptions=jobs,
                export_formats=["pdf"],
                export_template="modern"
            )
        """
        # Input validation
        if not job_descriptions:
            raise ValueError("job_descriptions list cannot be empty")

        if len(job_descriptions) > 50:
            raise ValueError(f"Maximum 50 jobs allowed, got {len(job_descriptions)}")

        if not Path(cv_file_path).exists():
            raise FileNotFoundError(f"CV file not found: {cv_file_path}")

        # Validate job description format
        for idx, job in enumerate(job_descriptions):
            if not isinstance(job, dict):
                raise ValueError(f"Job {idx} must be a dictionary")
            if "title" not in job or "description" not in job:
                raise ValueError(f"Job {idx} missing required fields 'title' or 'description'")

        # Create batch directory
        batch_id = f"batch_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}"
        batch_dir = Path(output_dir) / batch_id
        batch_dir.mkdir(parents=True, exist_ok=True)

        print(f"🚀 Starting batch processing: {len(job_descriptions)} jobs")
        print(f"📁 Output directory: {batch_dir}")
        print(f"⏱️  Rate limit: {rate_limit_delay}s between API calls")
        print("="*60 + "\n")

        # Extract CV content once (reuse for all jobs)
        print("🔍 Extracting CV content (one-time operation)...")
        batch_start_time = time.time()

        try:
            cv_content = self.extract_cv_content(cv_file_path)
            print(f"✅ Extracted {len(cv_content)} characters from CV\n")
        except Exception as e:
            print(f"❌ Failed to extract CV: {str(e)}")
            return {
                "batch_id": batch_id,
                "status": "failed",
                "error": f"CV extraction failed: {str(e)}",
                "total_jobs": len(job_descriptions),
                "successful": 0,
                "failed": len(job_descriptions)
            }

        # Process each job
        results = []
        successful_count = 0
        failed_count = 0

        for idx, job in enumerate(job_descriptions, 1):
            job_start_time = time.time()
            job_title = job.get("title", "Untitled")
            job_company = job.get("company", "")
            job_description = job["description"]

            # Display progress
            company_str = f" at {job_company}" if job_company else ""
            print(f"📝 Processing job {idx}/{len(job_descriptions)}: {job_title}{company_str}")

            # Process job with retry logic
            job_result = {
                "title": job_title,
                "company": job_company,
                "status": "pending"
            }

            retry_count = 0
            success = False

            while retry_count <= max_retries and not success:
                try:
                    # Step 1: Analyze CV against job
                    analysis = self.analyze_and_optimize(cv_content, job_description)
                    match_score = self._extract_match_score(analysis)

                    # Step 2: Generate optimized CV
                    optimized_cv = self.generate_optimized_cv(
                        cv_content,
                        job_description,
                        analysis,
                        format_style
                    )

                    # Step 3: Save output file
                    sanitized_title = self._sanitize_filename(job_title)
                    sanitized_company = self._sanitize_filename(job_company) if job_company else ""

                    if sanitized_company:
                        filename = f"optimized_cv_{sanitized_title}_{sanitized_company}.md"
                    else:
                        filename = f"optimized_cv_{sanitized_title}.md"

                    output_path = batch_dir / filename

                    with open(output_path, 'w', encoding='utf-8') as f:
                        f.write(optimized_cv)

                    # Export to additional formats if requested
                    exported_files = {"markdown": filename}
                    if export_formats:
                        for fmt in export_formats:
                            fmt = fmt.lower()
                            if fmt in ["pdf", "docx"]:
                                try:
                                    export_filename = str(Path(filename).with_suffix(f'.{fmt}'))
                                    export_path = batch_dir / export_filename
                                    self.export_cv(
                                        markdown_file=str(output_path),
                                        output_format=fmt,
                                        output_path=str(export_path),
                                        template=export_template
                                    )
                                    exported_files[fmt] = export_filename
                                except Exception as export_error:
                                    print(f"   ⚠️  Export to {fmt.upper()} failed: {str(export_error)}")

                    # Success
                    job_processing_time = time.time() - job_start_time
                    job_result.update({
                        "status": "success",
                        "match_score": match_score,
                        "output_files": exported_files,
                        "processing_time_seconds": round(job_processing_time, 2)
                    })

                    successful_count += 1
                    success = True
                    print(f"   ✅ Success | Match: {match_score} | Time: {job_processing_time:.1f}s")

                except Exception as e:
                    retry_count += 1
                    if retry_count <= max_retries:
                        backoff_delay = 2 ** (retry_count - 1)  # Exponential backoff: 1s, 2s, 4s
                        print(f"   ⚠️  Retry {retry_count}/{max_retries} after {backoff_delay}s: {str(e)}")
                        time.sleep(backoff_delay)
                    else:
                        # Max retries reached
                        job_processing_time = time.time() - job_start_time
                        job_result.update({
                            "status": "failed",
                            "error": f"Failed after {max_retries} retries: {str(e)}",
                            "processing_time_seconds": round(job_processing_time, 2)
                        })
                        failed_count += 1
                        print(f"   ❌ Failed after {max_retries} retries: {str(e)}\n")

            results.append(job_result)

            # Rate limiting (skip on last job)
            if idx < len(job_descriptions):
                time.sleep(rate_limit_delay)

        # Generate summary
        total_processing_time = time.time() - batch_start_time

        summary = {
            "batch_id": batch_id,
            "timestamp": datetime.now().isoformat(),
            "total_jobs": len(job_descriptions),
            "successful": successful_count,
            "failed": failed_count,
            "original_cv": str(Path(cv_file_path).absolute()),
            "jobs": results,
            "total_processing_time_seconds": round(total_processing_time, 2)
        }

        # Save summary.json
        summary_path = batch_dir / "summary.json"
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2)

        # Print final summary
        print("="*60)
        print("🎉 Batch Processing Complete!")
        print("="*60)
        print(f"✅ Successful: {successful_count}/{len(job_descriptions)}")
        print(f"❌ Failed: {failed_count}/{len(job_descriptions)}")
        print(f"⏱️  Total time: {total_processing_time:.1f}s")
        print(f"📊 Summary: {summary_path}")
        print(f"📁 Output directory: {batch_dir}")
        print("="*60)

        return summary

    def _load_template_config(self, template: str) -> Dict[str, Any]:
        """
        Load template configuration

        Args:
            template: Template name

        Returns:
            Template configuration dictionary
        """
        template_dir = Path(__file__).parent / "templates" / template
        config_path = template_dir / "config.json"

        if not config_path.exists():
            raise FileNotFoundError(f"Template '{template}' not found at {template_dir}")

        with open(config_path, 'r') as f:
            return json.load(f)

    def export_to_pdf(
        self,
        markdown_file: str,
        template: str = "professional",
        output_path: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Export markdown CV to PDF using WeasyPrint

        Args:
            markdown_file: Path to markdown file
            template: Template name (professional, modern, technical, minimal)
            output_path: Output PDF path (auto-generated if None)
            metadata: PDF metadata (title, author, subject, keywords)

        Returns:
            Path to generated PDF file

        Raises:
            ImportError: If WeasyPrint or markdown2 not installed
            FileNotFoundError: If template or markdown file not found
        """
        # Configure cairocffi to find GObject libraries on macOS BEFORE importing weasyprint
        if sys.platform == 'darwin':
            try:
                import cairocffi
                import ctypes.util

                # Override ctypes.util.find_library to look in Homebrew locations
                _original_find_library = ctypes.util.find_library

                def _find_library_homebrew(name):
                    """Custom library finder that checks Homebrew locations"""
                    # Map library names to actual files in Homebrew
                    homebrew_paths = {
                        'gobject-2.0': '/opt/homebrew/lib/libgobject-2.0.dylib',
                        'gobject-2.0-0': '/opt/homebrew/lib/libgobject-2.0.dylib',
                        'glib-2.0': '/opt/homebrew/lib/libglib-2.0.dylib',
                        'glib-2.0-0': '/opt/homebrew/lib/libglib-2.0.dylib',
                        'cairo': '/opt/homebrew/lib/libcairo.dylib',
                        'pango-1.0': '/opt/homebrew/lib/libpango-1.0.dylib',
                        'pangocairo-1.0': '/opt/homebrew/lib/libpangocairo-1.0.dylib',
                    }

                    # Check our custom paths first
                    if name in homebrew_paths and os.path.exists(homebrew_paths[name]):
                        return homebrew_paths[name]

                    # Fall back to original finder
                    return _original_find_library(name)

                # Monkey-patch the find_library function
                ctypes.util.find_library = _find_library_homebrew
            except ImportError:
                pass  # cairocffi not installed yet, will fail later

        try:
            from weasyprint import HTML, CSS
            import markdown2
        except ImportError as e:
            raise ImportError(
                f"Required package not installed: {e.name}. "
                "Install with: pip install weasyprint markdown2"
            )

        # Validate inputs
        md_path = Path(markdown_file)
        if not md_path.exists():
            raise FileNotFoundError(f"Markdown file not found: {markdown_file}")

        # Load template
        template_dir = Path(__file__).parent / "templates" / template
        css_path = template_dir / "styles.css"

        if not css_path.exists():
            raise FileNotFoundError(f"Template CSS not found: {css_path}")

        # Determine output path
        if output_path is None:
            output_path = str(md_path.with_suffix('.pdf'))

        # Read and convert markdown to HTML
        with open(markdown_file, 'r', encoding='utf-8') as f:
            md_content = f.read()

        html_content = markdown2.markdown(
            md_content,
            extras=['tables', 'fenced-code-blocks', 'header-ids', 'strike', 'task_list']
        )

        # Prepare metadata HTML tags
        meta_tags = ""
        if metadata:
            if 'title' in metadata:
                meta_tags += f'<title>{metadata["title"]}</title>\n'
            if 'author' in metadata:
                meta_tags += f'<meta name="author" content="{metadata["author"]}">\n'
            if 'keywords' in metadata:
                meta_tags += f'<meta name="keywords" content="{metadata["keywords"]}">\n'

        # Wrap in HTML document
        full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    {meta_tags}
</head>
<body>
    {html_content}
</body>
</html>"""

        # Generate PDF
        HTML(string=full_html).write_pdf(
            output_path,
            stylesheets=[CSS(filename=str(css_path))]
        )

        return output_path

    def export_to_docx(
        self,
        markdown_file: str,
        template: str = "professional",
        output_path: Optional[str] = None,
        metadata: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Export markdown CV to DOCX using pypandoc

        Args:
            markdown_file: Path to markdown file
            template: Template name (currently uses styles via CSS, DOCX templates optional)
            output_path: Output DOCX path (auto-generated if None)
            metadata: Document metadata (title, author, keywords)

        Returns:
            Path to generated DOCX file

        Raises:
            ImportError: If pypandoc not installed
            RuntimeError: If pandoc system command not found
            FileNotFoundError: If markdown file not found
        """
        try:
            import pypandoc
        except ImportError:
            raise ImportError(
                "pypandoc not installed. Install with: pip install pypandoc"
            )

        # Check if pandoc is installed
        try:
            pypandoc.get_pandoc_version()
        except OSError:
            raise RuntimeError(
                "Pandoc not found. Install pandoc:\n"
                "  macOS: brew install pandoc\n"
                "  Ubuntu/Debian: sudo apt-get install pandoc\n"
                "  Windows: choco install pandoc"
            )

        # Validate inputs
        md_path = Path(markdown_file).resolve()  # Get absolute path
        if not md_path.exists():
            raise FileNotFoundError(f"Markdown file not found: {markdown_file}")

        # Verify it's actually a markdown file
        if md_path.suffix.lower() not in ['.md', '.markdown', '.txt']:
            raise ValueError(
                f"Invalid file type: {md_path.suffix}. "
                f"Expected markdown file (.md, .markdown, or .txt), got: {markdown_file}"
            )

        # Determine output path
        if output_path is None:
            output_path = str(md_path.with_suffix('.docx'))
        else:
            output_path = str(Path(output_path).resolve())

        # Ensure output path is different from input
        if Path(output_path).resolve() == md_path:
            raise ValueError(f"Output path cannot be the same as input: {output_path}")

        # Delete output file if it exists (prevent Pandoc from getting confused)
        output_path_obj = Path(output_path)
        if output_path_obj.exists():
            try:
                output_path_obj.unlink()
            except Exception as e:
                raise RuntimeError(f"Could not delete existing output file {output_path}: {e}")

        # Prepare pandoc arguments
        extra_args = ['--standalone']

        # Add metadata if provided
        if metadata:
            if 'title' in metadata:
                extra_args.extend(['--metadata', f'title={metadata["title"]}'])
            if 'author' in metadata:
                extra_args.extend(['--metadata', f'author={metadata["author"]}'])

        # Convert using pypandoc
        try:
            pypandoc.convert_file(
                str(md_path),  # Use absolute path
                'docx',
                outputfile=str(output_path),
                extra_args=extra_args,
                format='markdown'  # Explicitly specify input format
            )
        except RuntimeError as e:
            error_msg = str(e)
            if "couldn't unpack docx container" in error_msg.lower():
                raise RuntimeError(
                    f"Pandoc failed to create DOCX file. This usually happens when:\n"
                    f"  1. Input file is not valid markdown: {md_path}\n"
                    f"  2. Output path has issues: {output_path}\n"
                    f"  3. Pandoc version is incompatible\n"
                    f"Original error: {error_msg}"
                )
            raise

        # Add additional metadata if python-docx is available
        try:
            from docx import Document
            doc = Document(output_path)
            core_props = doc.core_properties

            if metadata:
                if 'title' in metadata:
                    core_props.title = metadata['title']
                if 'author' in metadata:
                    core_props.author = metadata['author']
                if 'keywords' in metadata:
                    core_props.keywords = metadata['keywords']
                if 'comments' in metadata:
                    core_props.comments = metadata['comments']
                else:
                    core_props.comments = 'Generated by CV Optimizer Agent'

            doc.save(output_path)
        except ImportError:
            # python-docx not available, skip metadata enhancement
            pass

        return output_path

    def export_cv(
        self,
        markdown_file: str,
        output_format: str,
        output_path: Optional[str] = None,
        template: str = "professional",
        metadata: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Export optimized CV to PDF or DOCX format

        Args:
            markdown_file: Path to markdown CV file
            output_format: "pdf" or "docx"
            output_path: Output file path (auto-generated if None)
            template: Template name (professional, modern, technical, minimal)
            metadata: Document metadata (title, author, keywords, etc.)

        Returns:
            Path to generated file

        Raises:
            ValueError: If output_format is invalid
        """
        output_format = output_format.lower()

        if output_format == "pdf":
            return self.export_to_pdf(markdown_file, template, output_path, metadata)
        elif output_format == "docx":
            return self.export_to_docx(markdown_file, template, output_path, metadata)
        else:
            raise ValueError(f"Invalid output_format: {output_format}. Must be 'pdf' or 'docx'")

    def export_cv_batch(
        self,
        markdown_files: List[str],
        output_format: str,
        output_dir: str = "exports",
        template: str = "professional"
    ) -> List[str]:
        """
        Export multiple CVs to specified format

        Args:
            markdown_files: List of markdown file paths
            output_format: "pdf" or "docx"
            output_dir: Output directory for exported files
            template: Template name to use for all exports

        Returns:
            List of generated file paths
        """
        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        exported_files = []

        for md_file in markdown_files:
            md_path = Path(md_file)
            # Generate output filename in the export directory
            if output_format == "pdf":
                output_file = output_path / md_path.with_suffix('.pdf').name
            else:
                output_file = output_path / md_path.with_suffix('.docx').name

            try:
                result = self.export_cv(
                    markdown_file=md_file,
                    output_format=output_format,
                    output_path=str(output_file),
                    template=template
                )
                exported_files.append(result)
                print(f"✅ Exported: {result}")
            except Exception as e:
                print(f"❌ Failed to export {md_file}: {str(e)}")
                exported_files.append(None)

        return exported_files


# Example usage
if __name__ == "__main__":
    # Initialize the agent
    agent = CVOptimizerAgent()
    
    # Example job description
    job_description = """
    Senior Software Engineer - AI/ML Focus
    
    We're seeking an experienced Software Engineer with strong background in AI/ML 
    to join our team. You'll work on cutting-edge machine learning systems.
    
    Requirements:
    - 5+ years of software development experience
    - Strong Python programming skills
    - Experience with ML frameworks (TensorFlow, PyTorch)
    - Cloud platform experience (AWS, GCP, or Azure)
    - Bachelor's degree in Computer Science or related field
    
    Preferred:
    - Experience with LLMs and prompt engineering
    - Kubernetes and Docker experience
    - Strong problem-solving skills
    """
    
    # Optimize CV
    # Replace 'your_cv.pdf' with your actual CV file path
    try:
        result = agent.optimize_cv(
            cv_file_path="your_cv.pdf",  # Change this to your CV path
            job_description=job_description,
            format_style="professional",
            output_file="optimized_cv.md"
        )
        
        print("\n" + "="*60)
        print("🎉 CV Optimization Complete!")
        print("="*60)
        
    except FileNotFoundError:
        print("❌ CV file not found. Please update the cv_file_path with your actual CV file.")
        print("\nTo use this agent:")
        print("1. Set your ANTHROPIC_API_KEY environment variable")
        print("2. Update cv_file_path with your CV file path")
        print("3. Update job_description with your target job posting")
        print("4. Run the script!")
