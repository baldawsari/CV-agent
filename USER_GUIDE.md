# CV Optimizer Agent - Complete User Guide

> **An AI-powered CV/Resume optimization tool that tailors your CV to specific job descriptions using Claude AI**

## Table of Contents

1. [Overview](#overview)
2. [Installation](#installation)
3. [Quick Start](#quick-start)
4. [Core Features](#core-features)
5. [Usage Modes](#usage-modes)
6. [Version Management](#version-management)
7. [CV Comparison](#cv-comparison)
8. [Export Options](#export-options)
9. [Advanced Usage](#advanced-usage)
10. [Troubleshooting](#troubleshooting)

---

## Overview

The CV Optimizer Agent is an intelligent system that:
- 🎯 **Analyzes** your CV against job descriptions using Claude AI
- ✨ **Optimizes** content with ATS-friendly keywords and strong action verbs
- 📊 **Scores** your CV-job match and identifies gaps
- 📄 **Exports** to professional PDF/DOCX formats with templates
- 💾 **Tracks** versions for different companies and roles
- 🔍 **Compares** CV versions with detailed analytics

---

## Installation

### Prerequisites
- Python 3.8 or higher
- Anthropic API key ([Get one here](https://console.anthropic.com/))

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

**Core packages:**
- `anthropic` - Claude AI API client
- `weasyprint` - PDF export (requires system libraries)
- `markdown2` - Markdown to HTML conversion
- `pypandoc` - DOCX export (requires pandoc)
- `python-docx` - DOCX metadata
- `questionary` - Interactive mode
- `rich` - Beautiful terminal output

### Step 2: Install System Dependencies

**macOS:**
```bash
brew install pandoc cairo pango gdk-pixbuf libffi
```

**Ubuntu/Debian:**
```bash
sudo apt-get install pandoc libcairo2 libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0
```

### Step 3: Set API Key

```bash
export ANTHROPIC_API_KEY="your_api_key_here"
```

Or add to your `~/.bashrc` or `~/.zshrc`:
```bash
echo 'export ANTHROPIC_API_KEY="your_api_key_here"' >> ~/.zshrc
source ~/.zshrc
```

---

## Quick Start

### ⚠️ IMPORTANT: Set API Key First!

**Before running any commands, you MUST set your Anthropic API key:**

```bash
# Set the API key (required!)
export ANTHROPIC_API_KEY="your_api_key_here"

# Verify it's set
echo $ANTHROPIC_API_KEY
```

**To get an API key:**
1. Visit https://console.anthropic.com/
2. Sign up or log in
3. Go to API Keys section
4. Create a new key
5. Copy and export it as shown above

### Basic Usage

```bash
# Optimize your CV for a job (markdown output)
python3 cv_cli.py Resume.pdf job_des.txt

# With PDF export
python3 cv_cli.py Resume.pdf job_des.txt --format pdf

# With multiple formats
python3 cv_cli.py Resume.pdf job_des.txt --format pdf docx
```

**Example with your files:**
```bash
# First, set your API key
export ANTHROPIC_API_KEY="sk-ant-api03-..."

# Then run the optimization
python3 cv_cli.py Resume.pdf job_des.txt --format pdf --template modern --output maaden_cv.md
```

This will:
1. Extract text from `Resume.pdf`
2. Analyze against `job_des.txt` (Data Governance Lead role)
3. Generate optimized `data_governance_cv.md`
4. Export to `data_governance_cv.pdf` with modern template

---

## Core Features

### 1. CV Extraction

The agent supports multiple input formats:

**Supported Formats:**
- PDF (`.pdf`) - Uses Claude's document understanding API
- DOCX (`.docx`) - Microsoft Word documents
- TXT (`.txt`) - Plain text files

**Example:**
```python
from cv_optimizer_agent import CVOptimizerAgent

agent = CVOptimizerAgent()
content = agent.extract_cv_content("Resume.pdf")
print(f"Extracted {len(content)} characters")
```

### 2. Job Match Analysis

The agent analyzes your CV against job descriptions and provides:

- **Match Score** (X/10) - Overall compatibility rating
- **Matched Skills** - Skills from your CV that align with the job
- **Missing Skills** - Important keywords you should add
- **Optimization Strategy** - Detailed recommendations for improvement

**Output Structure:**
```json
{
  "match_score": "7/10 - Good foundation with room for improvement",
  "key_requirements": ["8-10 years experience", "Data Governance", "Informatica"],
  "matched_skills": ["Data Management", "Python", "Leadership"],
  "missing_skills": ["CDMP certification", "Microsoft Purview", "NDMO"],
  "optimization_strategy": {
    "professional_summary": "Tailor to emphasize governance experience",
    "skills_section": ["Add: Data Governance Framework", "Add: Regulatory Compliance"],
    "experience_focus": ["Highlight data governance initiatives"],
    "keywords_to_add": ["Data Stewardship", "Metadata Management", "PDPL"],
    "sections_to_enhance": ["Add compliance and governance achievements"]
  },
  "recommendations": [
    "Quantify data governance impact with metrics",
    "Add certification sections if applicable",
    "Emphasize cross-functional collaboration"
  ]
}
```

### 3. CV Optimization

The agent generates optimized CVs with:

- ✅ **ATS-Friendly Formatting** - Clean structure for applicant tracking systems
- ✅ **Keyword Integration** - Job-relevant terms naturally incorporated
- ✅ **Action Verbs** - Strong, impactful language
- ✅ **Quantifiable Achievements** - Numbers and metrics emphasized
- ✅ **Tailored Content** - Reframed to highlight relevant experience

**Available Styles:**
- `professional` (default) - Corporate, conservative
- `modern` - Contemporary design with visual elements
- `technical` - Developer/engineer focused
- `minimal` - Clean, simple layout

---

## Usage Modes

### Mode 1: Automatic Optimization

Fast, AI-driven optimization without user input.

```bash
# Basic automatic mode
python3 cv_cli.py Resume.pdf job_des.txt

# With specific style
python3 cv_cli.py Resume.pdf job_des.txt --style technical

# With output naming
python3 cv_cli.py Resume.pdf job_des.txt --output maaden_cv.md
```

### Mode 2: Interactive Optimization

Guided optimization where you select experiences, skills, and emphasis levels.

```bash
python3 cv_cli.py Resume.pdf job_des.txt --interactive
```

**Interactive Flow:**

1. **Initial Analysis** - View match score and gaps
2. **Choose Mode** - Interactive or automatic
3. **Select Experiences** - Pick relevant job roles
4. **Set Emphasis** - Choose focus level for each experience:
   - 🔥 Maximum (featured prominently)
   - ⭐ High (detailed description)
   - 📌 Medium (standard)
   - 📝 Brief (one-liner)
5. **Select Bullets** - Choose specific achievements to include
6. **Prioritize Skills** - Order skills by relevance (⭐ = in job description)
7. **Select Projects** - Pick relevant projects to showcase
8. **Add Notes** - Custom instructions (e.g., "Emphasize leadership")
9. **Review** - Confirm selections before generation

**Example Session:**
```
📊 INITIAL ANALYSIS
  Match Score: 7/10 - Good foundation with room for improvement
  ✓ Matched Skills: 12
    Data Management, Python, Leadership, Strategic Planning, SQL
  ⚠ Missing Skills: 5
    CDMP, Microsoft Purview, NDMO, Data Cataloging, Metadata Management

Would you like to guide the optimization interactively? (Y/n): y

💼 EXPERIENCE SELECTION
Select experiences to include (Space to toggle, Enter to confirm):
 ❯ ◉ Data Governance Manager at Tech Corp (2020-Present) [████████░░] 85%
   ◉ Senior Data Analyst at StartupXYZ (2018-2020) [██████░░░░] 65%
   ◯ Junior Developer at SmallCo (2015-2018) [███░░░░░░░] 30%

Configuring: Data Governance Manager at Tech Corp
Emphasis level?
 ❯ 🔥 Maximum (featured prominently)

Select bullet points:
 ◉ Led implementation of enterprise data governance framework... (95% match)
 ◉ Managed data quality initiatives resulting in 40% improvement... (90% match)
 ◯ Coordinated with IT teams on system updates... (45% match)
```

### Mode 3: Batch Processing

Optimize one CV for multiple jobs at once.

```python
from cv_optimizer_agent import CVOptimizerAgent

agent = CVOptimizerAgent()

jobs = [
    {
        "title": "Data Governance Lead",
        "company": "Maaden",
        "description": open("job_des.txt").read()
    },
    {
        "title": "Chief Data Officer",
        "company": "Saudi Aramco",
        "description": "..."
    },
    {
        "title": "Data Strategy Manager",
        "description": "..."
    }
]

result = agent.optimize_cv_batch(
    cv_file_path="Resume.pdf",
    job_descriptions=jobs,
    output_dir="optimized_batch",
    export_formats=["pdf"],
    export_template="professional",
    rate_limit_delay=2.0  # Seconds between API calls
)

print(f"✅ Successfully optimized: {result['successful']}/{result['total_jobs']}")
print(f"📁 Output directory: {result['batch_id']}")
```

**Output Structure:**
```
optimized_batch/
└── batch_2025-10-03_14-30-15/
    ├── optimized_cv_data_governance_lead_maaden.md
    ├── optimized_cv_data_governance_lead_maaden.pdf
    ├── optimized_cv_chief_data_officer_saudi_aramco.md
    ├── optimized_cv_chief_data_officer_saudi_aramco.pdf
    └── summary.json
```

**Summary JSON:**
```json
{
  "batch_id": "batch_2025-10-03_14-30-15",
  "total_jobs": 3,
  "successful": 3,
  "failed": 0,
  "jobs": [
    {
      "title": "Data Governance Lead",
      "company": "Maaden",
      "status": "success",
      "match_score": "8/10",
      "output_files": {
        "markdown": "optimized_cv_data_governance_lead_maaden.md",
        "pdf": "optimized_cv_data_governance_lead_maaden.pdf"
      },
      "processing_time_seconds": 15.3
    }
  ]
}
```

---

## Version Management

Track and manage CV versions for different applications.

### Save Versions Automatically

```python
from cv_optimizer_agent import CVOptimizerAgent

# Enable versioning on initialization
agent = CVOptimizerAgent(
    enable_versioning=True,
    version_storage_dir="cv_versions"
)

# Optimize and save version
result = agent.optimize_cv(
    cv_file_path="Resume.pdf",
    job_description=open("job_des.txt").read(),
    company="Maaden",
    role="Data Governance Lead",
    export_formats=["pdf", "docx"],
    save_version=True,
    version_notes="Applied for position via LinkedIn"
)

print(f"Version saved: {result['version_id']}")
# Output: v_20251003_143015_maaden_data_governance_lead
```

### CLI Commands

#### List Versions
```bash
# List all versions
python3 cv_versions_cli.py list

# Filter by company
python3 cv_versions_cli.py list --company Maaden

# Filter by role
python3 cv_versions_cli.py list --role "Data Governance"

# Verbose output with details
python3 cv_versions_cli.py list --verbose

# JSON output
python3 cv_versions_cli.py list --json
```

**Example Output:**
```
================================================================================
ID                                       Company              Role
--------------------------------------------------------------------------------
v_20251003_143015_maaden_data_governan  Maaden               Data Governance Lead
v_20251002_091230_aramco_chief_data_of  Saudi Aramco         Chief Data Officer
v_20251001_164522_sabic_data_strategy_  SABIC                Data Strategy Manager
================================================================================
Total: 3 version(s)
```

#### Show Version Details
```bash
# Basic info
python3 cv_versions_cli.py show v_20251003_143015_maaden_data_governan

# Include job description
python3 cv_versions_cli.py show v_20251003_143015_maaden_data_governan --show-jd

# Include CV content
python3 cv_versions_cli.py show v_20251003_143015_maaden_data_governan --show-content
```

**Example Output:**
```
================================================================================
VERSION: v_20251003_143015_maaden_data_governance_lead
================================================================================

Company:       Maaden
Role:          Data Governance Lead
Created:       2025-10-03T14:30:15
Match Score:   8/10
Template:      professional
Style:         professional

Files:
  Markdown: cv_versions/files/v_20251003_143015_maaden_data_governance_lead.md
  PDF:      cv_versions/files/v_20251003_143015_maaden_data_governance_lead.pdf
  DOCX:     cv_versions/files/v_20251003_143015_maaden_data_governance_lead.docx

Notes:
Applied for position via LinkedIn
```

#### Delete Version
```bash
# With confirmation prompt
python3 cv_versions_cli.py delete v_20251003_143015_maaden_data_governan

# Skip confirmation
python3 cv_versions_cli.py delete v_20251003_143015_maaden_data_governan --yes
```

#### Statistics
```bash
# View statistics
python3 cv_versions_cli.py stats

# JSON output
python3 cv_versions_cli.py stats --json
```

**Example Output:**
```
================================================================================
CV VERSION STATISTICS
================================================================================

Total Versions: 12

Top Companies (5):
  Maaden                         4 versions
  Saudi Aramco                   3 versions
  SABIC                          2 versions
  STC                            2 versions
  Accenture                      1 versions

Top Roles (5):
  Data Governance Lead           3 versions
  Chief Data Officer             2 versions
  Data Strategy Manager          2 versions
  Senior Data Architect          2 versions

Recent Versions (5):
  2025-10-03T14:30:15 | Maaden - Data Governance Lead
  2025-10-02T09:12:30 | Saudi Aramco - Chief Data Officer
  2025-10-01T16:45:22 | SABIC - Data Strategy Manager
```

#### Export Version
```bash
# Export to directory
python3 cv_versions_cli.py export v_20251003_143015_maaden_data_governan ./exported

# Without metadata
python3 cv_versions_cli.py export v_20251003_143015_maaden_data_governan ./exported --no-metadata
```

---

## CV Comparison

Compare different CV versions to see what changed.

### Compare Original vs Optimized

```bash
# CLI comparison
python3 cv_versions_cli.py compare Resume.pdf v_20251003_143015_maaden_data_governan

# HTML report
python3 cv_versions_cli.py compare Resume.pdf v_20251003_143015_maaden_data_governan \
  --format html --output comparison_report.html

# Summary only
python3 cv_versions_cli.py compare Resume.pdf v_20251003_143015_maaden_data_governan --summary-only
```

### Compare Two Versions

```bash
# Compare two saved versions
python3 cv_versions_cli.py compare v_20251002_091230_aramco_chief_data_of v_20251003_143015_maaden_data_governan
```

### Comparison Output

**CLI Display:**
```
📊 Comparison Summary
╭────────────────────────┬──────────┬───────────┬──────────╮
│ Metric                 │ Original │ Optimized │ Change   │
├────────────────────────┼──────────┼───────────┼──────────┤
│ Word Count             │ 450      │ 520       │ +70 (+15.6%) │
│ Total Skills           │ 18       │ 24        │ +6       │
│ Sections               │ -        │ -         │ +2 / -0  │
│ Enhanced Bullets       │ -        │ 12        │ 12 improved │
╰────────────────────────┴──────────┴───────────┴──────────╯

✓ Sections Added: Certifications, Professional Affiliations

📈 Quality Metrics
╭──────────────────────┬──────────┬───────────┬──────────╮
│ Metric               │ Original │ Optimized │ Change   │
├──────────────────────┼──────────┼───────────┼──────────┤
│ ATS Compatibility    │ 78.5/100 │ 92.0/100  │ +13.5    │
│ Readability Score    │ 62.3     │ 68.5      │ +6.2     │
│ Action Verb Density  │ 35.2%    │ 58.7%     │ +23.5%   │
│ Quantification Rate  │ 28.0%    │ 65.0%     │ +37.0%   │
╰──────────────────────┴──────────┴───────────┴──────────╯

📝 Detailed Changes

~ Professional Summary (modified)
  ✓ Quantification: Added 3 quantified metrics
  ✓ Stronger Action Verbs: ['led', 'architected', 'established']
  🔑 Keywords added: Data Governance Framework, Regulatory Compliance, Metadata Management
  Similarity: 45.2%

+ Certifications (added)
  ✓ Section Added
```

**HTML Report Features:**
- Side-by-side CV comparison
- Interactive change highlighting
- Quality metrics visualization
- Detailed change breakdown
- Print-friendly layout

### Python API

```python
from cv_comparator import CVComparator
from version_manager import CVVersionManager
from cv_comparison_formatters import CLIComparisonFormatter, HTMLComparisonFormatter

# Initialize
vm = CVVersionManager()
comparator = CVComparator(version_manager=vm)

# Compare
comparison = comparator.compare(
    source_a="Resume.pdf",
    source_b="v_20251003_143015_maaden_data_governan",
    comparison_type="full",  # full, summary, semantic
    job_description=open("job_des.txt").read()  # Optional
)

# Display in CLI
cli_formatter = CLIComparisonFormatter()
cli_formatter.display_comparison(comparison)

# Generate HTML report
html_formatter = HTMLComparisonFormatter()
report_path = html_formatter.generate_report(
    comparison,
    "comparison_report.html",
    original_content=open("Resume.pdf").read(),
    optimized_content="..."
)
```

---

## Export Options

### Templates

Four professional templates are available:

#### 1. Professional (Default)
- Clean, corporate layout
- Maximum ATS compatibility
- Standard fonts (Arial/Helvetica)
- Conservative colors

```bash
python3 cv_cli.py Resume.pdf job_des.txt --format pdf --template professional
```

#### 2. Modern
- Contemporary design
- Visual hierarchy
- Sans-serif fonts
- Accent colors

```bash
python3 cv_cli.py Resume.pdf job_des.txt --format pdf --template modern
```

#### 3. Technical
- Developer/engineer focused
- Monospace for code/skills
- Technical aesthetics
- Dark accents

```bash
python3 cv_cli.py Resume.pdf job_des.txt --format pdf --template technical
```

#### 4. Minimal
- Ultra-clean layout
- Maximum whitespace
- Simple typography
- Black and white

```bash
python3 cv_cli.py Resume.pdf job_des.txt --format pdf --template minimal
```

### Export Formats

#### Markdown (Default)
```bash
python3 cv_cli.py Resume.pdf job_des.txt --output data_governance_cv.md
```

#### PDF
```bash
# Basic PDF
python3 cv_cli.py Resume.pdf job_des.txt --format pdf

# With template
python3 cv_cli.py Resume.pdf job_des.txt --format pdf --template modern
```

#### DOCX (Microsoft Word)
```bash
# Basic DOCX
python3 cv_cli.py Resume.pdf job_des.txt --format docx

# Multiple formats
python3 cv_cli.py Resume.pdf job_des.txt --format pdf docx
```

#### Python API

```python
agent = CVOptimizerAgent()

# Export markdown to PDF
agent.export_to_pdf(
    markdown_file="optimized_cv.md",
    template="modern",
    output_path="cv_modern.pdf",
    metadata={
        "title": "Data Governance Lead - Maaden Application",
        "author": "Your Name",
        "keywords": "Data Governance, Leadership, Compliance"
    }
)

# Export to DOCX
agent.export_to_docx(
    markdown_file="optimized_cv.md",
    output_path="cv.docx",
    metadata={
        "title": "CV - Data Governance Lead",
        "author": "Your Name"
    }
)

# Batch export
agent.export_cv_batch(
    markdown_files=["cv1.md", "cv2.md", "cv3.md"],
    output_format="pdf",
    output_dir="pdf_exports",
    template="professional"
)
```

---

## Advanced Usage

### Custom Output Paths

```bash
# Specify markdown output
python3 cv_cli.py Resume.pdf job_des.txt --output ~/Desktop/maaden_application.md

# Auto-infer format from extension
python3 cv_cli.py Resume.pdf job_des.txt --output maaden_cv.pdf
# Creates: maaden_cv.md, then exports to maaden_cv.pdf

# Both formats
python3 cv_cli.py Resume.pdf job_des.txt --output maaden_cv.pdf --format docx
# Creates: maaden_cv.md, maaden_cv.pdf, maaden_cv.docx
```

### Job Description Sources

```bash
# From text file
python3 cv_cli.py Resume.pdf job_des.txt

# From markdown
python3 cv_cli.py Resume.pdf job_posting.md

# Direct text (short descriptions)
python3 cv_cli.py Resume.pdf "Data Governance Lead with 8+ years experience"
```

### Environment Variables

```bash
# API key
export ANTHROPIC_API_KEY="your_key"

# Custom storage directory
export CV_VERSIONS_DIR="~/Documents/cv_versions"

# Library paths (macOS)
export DYLD_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_LIBRARY_PATH"
```

### Python API - Full Example

```python
from cv_optimizer_agent import CVOptimizerAgent
from pathlib import Path

# Initialize with versioning
agent = CVOptimizerAgent(
    api_key="your_key",  # or use env variable
    enable_versioning=True,
    version_storage_dir="cv_versions"
)

# Complete workflow
result = agent.optimize_cv(
    cv_file_path="Resume.pdf",
    job_description=Path("job_des.txt").read_text(),
    format_style="professional",
    output_file="maaden_cv.md",
    export_formats=["pdf", "docx"],
    export_template="modern",
    company="Maaden",
    role="Data Governance Lead",
    save_version=True,
    version_notes="Applied via company website on 2025-10-03"
)

# Access results
print(f"Match Score: {result['analysis']}")
print(f"Version ID: {result['version_id']}")
print(f"Files created:")
for fmt, path in result['output_files'].items():
    print(f"  {fmt.upper()}: {path}")
```

---

## Troubleshooting

### Common Issues

#### 1. API Authentication Error (MOST COMMON ⚠️)
```
❌ Error: "Could not resolve authentication method. Expected either api_key or auth_token to be set."
```
**This means your API key is NOT set!**

**Solution:**
```bash
# Step 1: Get your API key from https://console.anthropic.com/
# Step 2: Set it in your terminal
export ANTHROPIC_API_KEY="sk-ant-api03-your_key_here"

# Step 3: Verify it's set correctly
echo $ANTHROPIC_API_KEY

# Step 4: Make it permanent (optional)
echo 'export ANTHROPIC_API_KEY="sk-ant-api03-your_key_here"' >> ~/.zshrc
source ~/.zshrc
```

**Note:** The API key should start with `sk-ant-api03-...` and is different for each user.

#### 2. PDF Export Fails (macOS)
```
Error: Library not loaded: libcairo.2.dylib
```
**Solution:**
```bash
# Install required libraries
brew install cairo pango gdk-pixbuf libffi

# Verify installation
ls /opt/homebrew/lib/libcairo*
```

#### 3. DOCX Export Fails
```
RuntimeError: Pandoc not found
```
**Solution:**
```bash
# macOS
brew install pandoc

# Ubuntu
sudo apt-get install pandoc

# Verify
pandoc --version
```

#### 4. Interactive Mode Missing Dependencies
```
ImportError: No module named 'questionary'
```
**Solution:**
```bash
pip install questionary rich
```

#### 5. PDF Extraction Fails
```
Failed to extract content from PDF: API key required
```
**Solution:**
The agent uses Claude API to extract text from PDFs. Ensure your API key is set.

#### 6. Version Not Found
```
Version not found: v_20251003_143015_maaden_data_governan
```
**Solution:**
```bash
# List available versions
python3 cv_versions_cli.py list

# Use exact version ID (case-sensitive)
```

### Debug Mode

```bash
# Enable verbose output
python3 cv_cli.py Resume.pdf job_des.txt -v

# Show traceback on errors
python3 cv_cli.py Resume.pdf job_des.txt 2>&1 | tee debug.log
```

### Performance Tips

1. **Batch Processing** - Use `optimize_cv_batch()` for multiple jobs
2. **Rate Limiting** - Adjust `rate_limit_delay` to avoid API throttling
3. **Version Storage** - Periodically clean old versions to save disk space
4. **Export Caching** - Reuse markdown files for multiple export formats

---

## Complete Example Workflow

Here's a real-world example using your files:

```bash
# Step 1: Set up environment (CRITICAL - DO THIS FIRST!)
export ANTHROPIC_API_KEY="sk-ant-api03-your_actual_key_here"

# Verify the key is set
echo $ANTHROPIC_API_KEY

# Step 2: Optimize for Maaden Data Governance role
python3 cv_cli.py Resume.pdf job_des.txt \
  --interactive \
  --format pdf docx \
  --template professional \
  --output maaden_data_governance_cv.md

# Step 3: Review the analysis and make selections interactively
# (Follow interactive prompts)

# Step 4: Save as version (if enabled versioning)
# The version is saved automatically: v_20251003_143015_maaden_data_governance_lead

# Step 5: List your versions
python3 cv_versions_cli.py list

# Step 6: Compare with original
python3 cv_versions_cli.py compare Resume.pdf v_20251003_143015_maaden_data_governance_lead \
  --format html \
  --output maaden_comparison.html

# Step 7: Export version to share
python3 cv_versions_cli.py export v_20251003_143015_maaden_data_governance_lead ~/Desktop/maaden_application

# Step 8: View statistics
python3 cv_versions_cli.py stats
```

**Output Files:**
```
maaden_data_governance_cv.md      # Markdown source
maaden_data_governance_cv.pdf     # Professional PDF
maaden_data_governance_cv.docx    # Word document
maaden_comparison.html            # Comparison report
cv_versions/                      # Version storage
  ├── versions.db                 # SQLite database
  └── files/
      ├── v_20251003_143015_maaden_data_governance_lead.md
      ├── v_20251003_143015_maaden_data_governance_lead.pdf
      └── v_20251003_143015_maaden_data_governance_lead.docx
```

---

## Summary of Commands

### Quick Reference

```bash
# Basic optimization
python3 cv_cli.py <cv_file> <job_description>

# With options
python3 cv_cli.py <cv_file> <job_description> \
  --interactive \
  --format pdf docx \
  --template modern \
  --style professional \
  --output custom_name.md

# Version management
python3 cv_versions_cli.py list [--company X] [--role Y]
python3 cv_versions_cli.py show <version_id>
python3 cv_versions_cli.py delete <version_id>
python3 cv_versions_cli.py stats
python3 cv_versions_cli.py export <version_id> <dir>

# Comparison
python3 cv_versions_cli.py compare <source_a> <source_b> \
  [--format cli|html|json] \
  [--output file.html]
```

### Python API Quick Reference

```python
from cv_optimizer_agent import CVOptimizerAgent

agent = CVOptimizerAgent(enable_versioning=True)

# Single optimization
result = agent.optimize_cv(
    cv_file_path="Resume.pdf",
    job_description="...",
    company="Maaden",
    role="Data Governance Lead",
    export_formats=["pdf"],
    save_version=True
)

# Batch processing
result = agent.optimize_cv_batch(
    cv_file_path="Resume.pdf",
    job_descriptions=[...],
    export_formats=["pdf"]
)

# Export
agent.export_to_pdf("cv.md", template="modern")
agent.export_to_docx("cv.md", output_path="cv.docx")
```

---

## Support & Resources

- **Documentation:** [CLAUDE.md](CLAUDE.md)
- **Templates:** [templates/](templates/)
- **Requirements:** [requirements.txt](requirements.txt)

---

**Happy Job Hunting! 🚀**

*Generated for CV Optimizer Agent v0.4.0*
