# CV Optimizer Agent 🚀

> **AI-powered CV/Resume optimization tool that tailors your CV to specific job descriptions using Claude AI**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Anthropic Claude](https://img.shields.io/badge/Powered%20by-Claude%20AI-purple.svg)](https://www.anthropic.com/)

## 🌟 Features

- **🎯 Smart Analysis** - AI-powered CV analysis against job descriptions with match scoring
- **✨ ATS Optimization** - Keywords, action verbs, and formatting optimized for Applicant Tracking Systems
- **📄 Multiple Formats** - Export to Markdown, PDF, and DOCX with professional templates
- **💾 Version Tracking** - Save and manage CV versions for different companies/roles
- **🔍 Comparison Engine** - Compare CV versions with detailed analytics and quality metrics
- **🤖 Interactive Mode** - Guided optimization with AI-assisted selection
- **📊 Batch Processing** - Optimize one CV for multiple jobs at once
- **🎨 Professional Templates** - 4 beautiful templates (Professional, Modern, Technical, Minimal)

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [Installation](#installation)
- [Usage](#usage)
- [Features Overview](#features-overview)
- [Documentation](#documentation)
- [Examples](#examples)
- [Requirements](#requirements)
- [Contributing](#contributing)
- [License](#license)

## ⚡ Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/CV-agent.git
cd CV-agent

# 2. Install dependencies
pip install -r requirements.txt

# macOS system dependencies
brew install pandoc cairo pango gdk-pixbuf libffi

# 3. Set your Anthropic API key
export ANTHROPIC_API_KEY="sk-ant-api03-your_key_here"

# 4. Optimize your CV
python3 cv_cli.py your_cv.pdf job_description.txt --format pdf --template modern
```

## 🔧 Installation

### Prerequisites

- **Python 3.8+**
- **Anthropic API Key** - Get one at [console.anthropic.com](https://console.anthropic.com/)

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Install System Dependencies

**macOS:**
```bash
brew install pandoc cairo pango gdk-pixbuf libffi
```

**Ubuntu/Debian:**
```bash
sudo apt-get install pandoc libcairo2 libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0
```

**Windows:**
```bash
# Using Chocolatey
choco install pandoc

# For PDF export, install GTK3 runtime
# Download from: https://github.com/tschoonj/GTK-for-Windows-Runtime-Environment-Installer
```

### Step 3: Set API Key

```bash
# Temporary (current session)
export ANTHROPIC_API_KEY="your_api_key_here"

# Permanent (add to ~/.zshrc or ~/.bashrc)
echo 'export ANTHROPIC_API_KEY="your_api_key_here"' >> ~/.zshrc
source ~/.zshrc
```

## 💻 Usage

### Basic Command Line

```bash
# Simple optimization (markdown output)
python3 cv_cli.py my_cv.pdf job_description.txt

# With PDF export
python3 cv_cli.py my_cv.pdf job_description.txt --format pdf

# Multiple formats with custom template
python3 cv_cli.py my_cv.pdf job_description.txt \
  --format pdf docx \
  --template modern \
  --output output/optimized_cv.md
```

### Interactive Mode

```bash
python3 cv_cli.py my_cv.pdf job_description.txt --interactive
```

Interactive mode guides you through:
- 📊 View initial match analysis
- 💼 Select relevant work experiences
- ⭐ Set emphasis levels for each role
- 📝 Choose specific achievements
- 🎯 Prioritize skills
- 📂 Select projects to showcase

### Python API

```python
from cv_optimizer_agent import CVOptimizerAgent

# Initialize agent
agent = CVOptimizerAgent(enable_versioning=True)

# Optimize CV
result = agent.optimize_cv(
    cv_file_path="my_cv.pdf",
    job_description=open("job_description.txt").read(),
    format_style="professional",
    export_formats=["pdf", "docx"],
    export_template="modern",
    company="Company Name",
    role="Job Title",
    save_version=True
)

print(f"Match Score: {result['analysis']}")
print(f"Version ID: {result['version_id']}")
```

### Batch Processing

Optimize one CV for multiple jobs:

```python
from cv_optimizer_agent import CVOptimizerAgent

agent = CVOptimizerAgent()

jobs = [
    {"title": "Senior Data Engineer", "company": "TechCorp", "description": "..."},
    {"title": "ML Engineer", "company": "AI Startup", "description": "..."},
    {"title": "Data Scientist", "description": "..."}
]

result = agent.optimize_cv_batch(
    cv_file_path="my_cv.pdf",
    job_descriptions=jobs,
    export_formats=["pdf"],
    output_dir="batch_output"
)
```

## 🎨 Templates

Four professional templates available:

| Template | Description | Best For |
|----------|-------------|----------|
| **Professional** | Clean, corporate layout | Traditional industries, maximum ATS compatibility |
| **Modern** | Contemporary design with visual hierarchy | Tech companies, startups, creative roles |
| **Technical** | Developer-focused with monospace elements | Software engineering, technical positions |
| **Minimal** | Ultra-clean with maximum whitespace | Design roles, minimalist aesthetic |

```bash
# Use a specific template
python3 cv_cli.py my_cv.pdf job_description.txt --format pdf --template modern
```

## 📦 Features Overview

### 1. CV Analysis & Optimization
- Extract content from PDF, DOCX, or TXT files
- Analyze CV against job description using Claude AI
- Generate match score (X/10) with detailed gap analysis
- Identify matched/missing skills
- Provide optimization strategy with actionable recommendations

### 2. Version Management
```bash
# List all versions
python3 cv_versions_cli.py list

# Show version details
python3 cv_versions_cli.py show <version_id>

# Compare versions
python3 cv_versions_cli.py compare <version_a> <version_b>

# View statistics
python3 cv_versions_cli.py stats

# Export version
python3 cv_versions_cli.py export <version_id> <output_dir>
```

### 3. CV Comparison
- Side-by-side comparison of CV versions
- Quality metrics (ATS compatibility, readability, action verb density)
- Detailed change tracking (added/modified/removed sections)
- HTML report generation with visual diff
- Semantic similarity analysis

### 4. Export Options
- **Markdown** - Source format with clean structure
- **PDF** - Professional documents via WeasyPrint
- **DOCX** - Microsoft Word format via Pandoc

## 📚 Documentation

- **[Complete User Guide](USER_GUIDE.md)** - Comprehensive documentation with examples
- **[CLAUDE.md](CLAUDE.md)** - Project overview and architecture
- **[requirements.txt](requirements.txt)** - Python dependencies

## 🎯 Examples

### Example 1: Optimize for a Specific Job

```bash
python3 cv_cli.py Resume.pdf job_description.txt \
  --format pdf docx \
  --template professional \
  --output output/senior_engineer_cv.md
```

**Output:**
- `output/senior_engineer_cv.md` - Markdown source
- `output/senior_engineer_cv.pdf` - Professional PDF
- `output/senior_engineer_cv.docx` - Word document

### Example 2: Interactive Optimization with Versioning

```bash
python3 cv_cli.py Resume.pdf job_description.txt \
  --interactive \
  --format pdf \
  --template modern
```

Follow interactive prompts to select:
- Which experiences to include
- Emphasis level for each role
- Specific achievements to highlight
- Skills to prioritize

### Example 3: Compare Original vs Optimized

```bash
# After optimization, compare versions
python3 cv_versions_cli.py compare Resume.pdf v_20251003_143015_company_role \
  --format html \
  --output comparison_report.html
```

View detailed metrics:
- Word count changes
- Skills added/removed
- ATS compatibility improvement
- Action verb density increase
- Quantification rate improvement

## 🛠️ Requirements

### Python Packages
```
anthropic>=0.40.0
weasyprint>=63.1
markdown2>=2.5.1
pypandoc>=1.14
python-docx>=1.1.2
questionary>=2.0.1
rich>=13.9.4
```

### System Dependencies
- **Pandoc** - Document conversion (DOCX export)
- **Cairo, Pango, GDK-PixBuf** - PDF rendering (macOS/Linux)
- **GTK3 Runtime** - PDF rendering (Windows)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Development Setup

```bash
# Clone the repository
git clone https://github.com/yourusername/CV-agent.git
cd CV-agent

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install system dependencies (macOS)
brew install pandoc cairo pango gdk-pixbuf libffi
```

### Future Features (Roadmap)

- [ ] Web interface for easier access
- [ ] Support for more AI models (GPT-4, Gemini)
- [ ] LinkedIn profile import
- [ ] Cover letter generation
- [ ] Interview preparation based on CV
- [ ] Multi-language support
- [ ] ATS score prediction
- [ ] Skill gap analysis with learning recommendations

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

This tool is designed to help optimize CVs while maintaining truthfulness. **Never fabricate experience, skills, or qualifications.** The agent reframes and emphasizes relevant experience but does not create false information.

## 🙏 Acknowledgments

- **Anthropic Claude AI** - Powering the intelligent analysis and optimization
- **WeasyPrint** - PDF generation
- **Pandoc** - Document conversion

## 📞 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Check the [User Guide](USER_GUIDE.md) for detailed documentation

---

**Made with ❤️ using Claude AI**

*Happy Job Hunting! 🚀*
