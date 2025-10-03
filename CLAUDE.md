# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains two CV/resume optimization agents that use AI to tailor CVs to specific job descriptions:

1. **cv_optimizer_agent.py** - Production-ready agent using Anthropic's Claude API
2. **cv-agent.py** - Alternative implementation using xAI's Grok API (requires configuration)

## Architecture

### CVOptimizerAgent (cv_optimizer_agent.py)

The main agent follows a three-step pipeline:

1. **Extract CV Content** ([cv_optimizer_agent.py:40-82](cv_optimizer_agent.py#L40-L82))
   - Supports PDF, DOCX, and TXT formats
   - Uses Claude's document understanding API for PDF/DOCX via base64 encoding
   - Direct text decoding for plain text files

2. **Analyze and Optimize** ([cv_optimizer_agent.py:84-129](cv_optimizer_agent.py#L84-L129))
   - Analyzes CV against job description
   - Generates match score, identifies missing skills, and creates optimization strategy
   - Returns structured JSON analysis with recommendations

3. **Generate Optimized CV** ([cv_optimizer_agent.py:131-191](cv_optimizer_agent.py#L131-L191))
   - Creates tailored CV in markdown format
   - Incorporates ATS-friendly keywords
   - Maintains truthfulness while reframing experiences
   - Outputs with clear professional sections

The complete pipeline is orchestrated by the `optimize_cv()` method ([cv_optimizer_agent.py:193-238](cv_optimizer_agent.py#L193-L238)).

### Grok Agent (cv-agent.py)

Simpler implementation with similar three-step approach:
- Analyzes job description to extract requirements
- Extracts CV sections
- Optimizes CV content and generates markdown output

## Running the Agents

### cv_optimizer_agent.py (Recommended)

```bash
# Set your Anthropic API key
export ANTHROPIC_API_KEY="your_api_key_here"

# Run the agent
python cv_optimizer_agent.py
```

Before running, update the example usage section:
- Replace `cv_file_path="your_cv.pdf"` with actual CV path ([cv_optimizer_agent.py:270](cv_optimizer_agent.py#L270))
- Update `job_description` variable with target job posting ([cv_optimizer_agent.py:247-264](cv_optimizer_agent.py#L247-L264))

### cv-agent.py

```bash
# Configure API credentials first
# Edit cv-agent.py and set API_KEY on line 6

python cv-agent.py
```

Update sample data in the `__main__` block ([cv-agent.py:105-124](cv-agent.py#L105-L124)) before running.

## Key Implementation Details

### Document Processing
- The agent uses Anthropic's document API with base64 encoding for PDF/DOCX files
- Media type mapping is handled in [cv_optimizer_agent.py:30-38](cv_optimizer_agent.py#L30-L38)
- Document extraction preserves structure and all CV sections

### Model Configuration
- Uses `claude-sonnet-4-20250514` model ([cv_optimizer_agent.py:20](cv_optimizer_agent.py#L20))
- Token limits: 4000 for extraction, 3000 for analysis, 8000 for generation

### Output Format
- Optimized CVs are generated in markdown format for easy conversion
- Default output file: `optimized_cv.md`
- Can specify custom format styles: "professional", "modern", "technical"

## API Requirements

- **cv_optimizer_agent.py**: Requires `ANTHROPIC_API_KEY` environment variable
- **cv-agent.py**: Requires xAI API key configured in source code (line 6)