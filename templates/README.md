# CV Export Templates

This directory contains templates for exporting optimized CVs to PDF and DOCX formats.

## Available Templates

### 1. Professional (Default)
- **Best for:** Corporate roles, traditional industries, ATS-heavy companies
- **Style:** Clean, corporate-friendly with subtle blue accents
- **Font:** Arial/Helvetica (ATS-safe)
- **Features:**
  - Strong section borders
  - Conservative color palette
  - Optimal whitespace for readability
  - Maximum ATS compatibility

### 2. Modern
- **Best for:** Startups, creative-tech roles, contemporary companies
- **Style:** Contemporary design with modern typography
- **Font:** Segoe UI (clean, modern)
- **Features:**
  - Left-border section markers
  - Subtle color accents
  - Modern spacing and typography
  - Fresh, current aesthetic

### 3. Technical
- **Best for:** Software engineering, DevOps, technical roles
- **Style:** Code-friendly with monospace elements
- **Font:** Roboto/Ubuntu with monospace headings
- **Features:**
  - Code block support
  - Technical aesthetic
  - Terminal-inspired design
  - Perfect for developer portfolios

### 4. Minimal
- **Best for:** Academic, research, design portfolios
- **Style:** Ultra-clean with maximum whitespace
- **Font:** Times New Roman (classic, readable)
- **Features:**
  - Centered headings
  - Generous margins
  - Serif typography
  - Elegant simplicity

## Template Structure

Each template directory contains:

```
template_name/
├── config.json      # Template configuration and metadata
└── styles.css       # PDF styling (used by WeasyPrint)
```

### config.json
Defines template metadata, colors, fonts, and margins.

### styles.css
CSS stylesheet for PDF generation. Includes:
- Typography and spacing
- Color scheme
- Section styling
- Print-specific formatting

## ATS Optimization

All templates are optimized for Applicant Tracking Systems (ATS):

✅ **Standard fonts** - Arial, Helvetica, Times New Roman, Roboto
✅ **No headers/footers** - Content in main body only
✅ **Simple structure** - Clear hierarchy, no complex layouts
✅ **No images** - Text-based only for maximum parsability
✅ **Standard bullets** - Simple list markers (•, -, —)
✅ **Proper headings** - Semantic H1, H2, H3 structure

## Creating Custom Templates

To create a custom template:

1. **Create template directory:**
   ```bash
   mkdir templates/my_template
   ```

2. **Create config.json:**
   ```json
   {
     "name": "My Template",
     "description": "Custom template description",
     "font_family": "Arial, sans-serif",
     "font_size": 11,
     "margins": {
       "top": "1in",
       "bottom": "1in",
       "left": "0.75in",
       "right": "0.75in"
     },
     "colors": {
       "heading": "#000000",
       "subheading": "#333333",
       "body": "#000000",
       "accent": "#0066CC"
     },
     "ats_optimized": true,
     "supports_icons": false,
     "line_height": 1.5
   }
   ```

3. **Create styles.css:**
   Use existing templates as reference. Key elements to style:
   - `body` - Base font and line height
   - `h1` - Name/title
   - `h2` - Section headings
   - `h3`, `h4` - Subsections
   - `ul`, `li` - Lists
   - `code`, `pre` - Technical content
   - `table`, `th`, `td` - Tabular data

4. **Test your template:**
   ```python
   agent = CVOptimizerAgent()
   agent.export_cv(
       markdown_file="cv.md",
       output_format="pdf",
       template="my_template"
   )
   ```

## Best Practices

### Typography
- Use web-safe fonts for compatibility
- Limit to 2-3 font families max
- Keep body text 10-12pt for readability
- Use font weights for hierarchy (not just size)

### Colors
- Limit color palette to 3-4 colors
- Ensure good contrast (minimum 4.5:1 ratio)
- Use colors sparingly for accents
- Test in black & white (some ATS strip colors)

### Spacing
- Generous margins (min 0.75in recommended)
- Consistent line height (1.4-1.8)
- Space between sections (1-2em)
- Avoid orphans/widows (page breaks)

### ATS Compatibility
- Avoid: tables for layout, text boxes, images, columns
- Use: simple bullets, clear headings, standard fonts
- Test: Upload to ATS checker tools (Jobscan, etc.)

## Troubleshooting

### PDF Generation Issues

**Problem:** Fonts not rendering correctly
- **Solution:** Install system fonts or use web-safe alternatives

**Problem:** Content overflow/page breaks
- **Solution:** Adjust margins in config.json or use `page-break` CSS

**Problem:** Colors not showing
- **Solution:** Check WeasyPrint supports the color format (hex, rgb)

### DOCX Generation Issues

**Problem:** Pandoc not found
- **Solution:** Install Pandoc system-wide (`brew install pandoc`)

**Problem:** Template not applying
- **Solution:** Verify template.docx reference doc exists and is valid

## Usage Examples

### Export with specific template:
```python
# PDF with modern template
agent.export_cv(
    markdown_file="optimized_cv.md",
    output_format="pdf",
    template="modern"
)

# DOCX with technical template
agent.export_cv(
    markdown_file="optimized_cv.md",
    output_format="docx",
    template="technical"
)
```

### Batch export with custom template:
```python
result = agent.optimize_cv_batch(
    cv_file_path="cv.pdf",
    job_descriptions=jobs,
    export_formats=["pdf", "docx"],
    export_template="professional"
)
```

## Template Testing Checklist

When creating/modifying templates:

- [ ] Test PDF generation with sample CV
- [ ] Test DOCX generation with sample CV
- [ ] Verify ATS compatibility (upload to checker)
- [ ] Check readability in multiple PDF viewers
- [ ] Test with long content (3+ pages)
- [ ] Verify special characters render correctly
- [ ] Test with tables, lists, code blocks
- [ ] Check page breaks and margins
- [ ] Validate colors print well in black & white
- [ ] Ensure consistent spacing throughout

## Resources

- **ATS Testing:** [Jobscan.co](https://www.jobscan.co), [Resume Worded](https://resumeworded.com)
- **Fonts:** [Google Fonts](https://fonts.google.com), [Font Squirrel](https://www.fontsquirrel.com)
- **Color Palettes:** [Coolors.co](https://coolors.co), [Adobe Color](https://color.adobe.com)
- **CSS Reference:** [MDN Web Docs](https://developer.mozilla.org/en-US/docs/Web/CSS)
- **WeasyPrint Docs:** [WeasyPrint.org](https://weasyprint.org)
