"""
CV Comparator - Compare CV versions with intelligent diff analysis

Provides comprehensive comparison between original and optimized CVs,
or between multiple CV versions, with intelligent highlighting of changes.
"""

import difflib
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple
from dataclasses import dataclass, asdict

# Optional imports for quality metrics
try:
    import textstat
    TEXTSTAT_AVAILABLE = True
except ImportError:
    TEXTSTAT_AVAILABLE = False

try:
    from rapidfuzz import fuzz
    RAPIDFUZZ_AVAILABLE = True
except ImportError:
    RAPIDFUZZ_AVAILABLE = False


@dataclass
class ComparisonSummary:
    """Summary statistics for CV comparison"""
    original_word_count: int
    optimized_word_count: int
    word_count_change: int
    word_count_change_pct: float
    original_skill_count: int
    optimized_skill_count: int
    skill_count_change: int
    sections_added: List[str]
    sections_removed: List[str]
    bullets_enhanced: int
    original_match_score: str = "N/A"
    optimized_match_score: str = "N/A"


@dataclass
class ChangeDetail:
    """Details about a specific change"""
    section: str
    change_type: str  # added, removed, modified
    original: str
    optimized: str
    improvements: List[Dict[str, Any]]
    keywords_added: List[str]
    similarity_score: float = 0.0


class CVComparator:
    """
    Main comparison engine for CV analysis

    Features:
    - Original vs Optimized comparison
    - Version vs Version comparison
    - Multiple version matrix comparison
    - Text diff with semantic understanding
    - Quality metrics calculation
    - Multiple output formats (CLI, HTML, JSON)
    """

    def __init__(self, version_manager=None):
        """
        Initialize comparator

        Args:
            version_manager: Optional CVVersionManager instance
        """
        self.version_manager = version_manager

        # Action verbs for enhancement detection
        self.strong_action_verbs = {
            'led', 'managed', 'developed', 'engineered', 'architected',
            'designed', 'implemented', 'built', 'created', 'optimized',
            'improved', 'increased', 'reduced', 'achieved', 'delivered',
            'launched', 'established', 'spearheaded', 'orchestrated'
        }

        self.weak_action_verbs = {
            'worked', 'helped', 'did', 'made', 'assisted',
            'participated', 'involved', 'responsible', 'handled'
        }

    def compare(
        self,
        source_a: Union[str, Dict],
        source_b: Union[str, Dict],
        comparison_type: str = "full",
        output_format: str = "json",
        job_description: Optional[str] = None
    ) -> Union[Dict, str]:
        """
        Main comparison method

        Args:
            source_a: Original CV (path, version_id, or dict with 'content' key)
            source_b: Optimized CV (path, version_id, or dict with 'content' key)
            comparison_type: Level of detail ('full', 'summary', 'semantic')
            output_format: Output format ('cli', 'html', 'json')
            job_description: Optional job description for keyword analysis

        Returns:
            Comparison result in requested format
        """
        # Load CVs
        cv_a = self._load_cv(source_a)
        cv_b = self._load_cv(source_b)

        # Parse into structured format
        parsed_a = self._parse_cv(cv_a)
        parsed_b = self._parse_cv(cv_b)

        # Generate comparison
        comparison = {
            'metadata': {
                'comparison_id': self._generate_id(),
                'timestamp': datetime.now().isoformat(),
                'source_a': self._get_source_info(source_a),
                'source_b': self._get_source_info(source_b),
                'comparison_type': comparison_type
            },
            'summary': self._generate_summary(parsed_a, parsed_b),
            'detailed_changes': self._generate_detailed_changes(parsed_a, parsed_b, job_description),
            'quality_metrics': self._compare_quality_metrics(cv_a, cv_b)
        }

        # Format output
        if output_format == 'json':
            return comparison
        else:
            # CLI and HTML formatting will be handled by formatters
            return comparison

    def compare_multiple(
        self,
        sources: List[Union[str, Dict]],
        output_format: str = "matrix"
    ) -> Dict:
        """
        Compare multiple versions in matrix format

        Args:
            sources: List of CV sources (paths, version_ids, or dicts)
            output_format: Output format ('matrix', 'json')

        Returns:
            Comparison matrix
        """
        if len(sources) < 2:
            raise ValueError("Need at least 2 sources for comparison")

        # Load all CVs
        cvs = [self._load_cv(src) for src in sources]
        parsed = [self._parse_cv(cv) for cv in cvs]

        # Generate comparison matrix
        matrix = self._generate_comparison_matrix(sources, parsed)

        return matrix

    def _load_cv(self, source: Union[str, Dict]) -> str:
        """
        Load CV content from various sources

        Args:
            source: Path, version_id, or dict with 'content' key

        Returns:
            CV content as string
        """
        # If it's a dict with content key
        if isinstance(source, dict) and 'content' in source:
            return source['content']

        # If it's a string, could be path or version_id
        if isinstance(source, str):
            path = Path(source)

            # Try as file path first
            if path.exists():
                # Check if it's a PDF or DOCX - need special handling
                file_ext = path.suffix.lower()
                if file_ext in ['.pdf', '.docx']:
                    # Use CVOptimizerAgent to extract content from PDF/DOCX
                    # This requires Claude API access (ANTHROPIC_API_KEY)
                    try:
                        import sys
                        # Show progress for large PDFs
                        print(f"📄 Extracting text from {path.name}...", file=sys.stderr)

                        from cv_optimizer_agent import CVOptimizerAgent
                        agent = CVOptimizerAgent()
                        content = agent.extract_cv_content(str(path))

                        print(f"✅ Extracted {len(content)} characters from {path.name}", file=sys.stderr)
                        return content
                    except Exception as e:
                        error_msg = str(e)
                        if "authentication" in error_msg.lower() or "api" in error_msg.lower():
                            raise ValueError(
                                f"Failed to extract content from {file_ext.upper()}: API key required. "
                                f"Set ANTHROPIC_API_KEY environment variable."
                            )
                        raise ValueError(f"Failed to extract content from {file_ext.upper()} file: {e}")
                else:
                    # Plain text or markdown file
                    with open(path, 'r', encoding='utf-8') as f:
                        return f.read()

            # Try as version_id if version_manager available
            if self.version_manager:
                version = self.version_manager.get_version(source)
                if version and 'markdown_content' in version:
                    return version['markdown_content']

            # If file doesn't exist and no version found
            raise ValueError(f"Could not load CV from source: {source}")

        raise ValueError(f"Invalid source type: {type(source)}")

    def _parse_cv(self, content: str) -> Dict[str, Any]:
        """
        Parse CV content into structured sections

        Args:
            content: CV markdown content

        Returns:
            Parsed CV structure
        """
        sections = {}
        current_section = None
        current_content = []

        lines = content.split('\n')

        for line in lines:
            # Detect major section headers (# Header or ## Header, but not ###)
            # Count the number of # at the start
            stripped = line.strip()
            if stripped.startswith('#'):
                # Count leading #
                hash_count = len(stripped) - len(stripped.lstrip('#'))

                # Only treat # and ## as section headers, ### are subsections
                if hash_count <= 2:
                    # Save previous section
                    if current_section:
                        sections[current_section] = '\n'.join(current_content).strip()

                    # Start new section
                    current_section = stripped.lstrip('#').strip().lower()
                    current_content = []
                else:
                    # This is a subsection (###), include in current section
                    current_content.append(line)
            else:
                current_content.append(line)

        # Save last section
        if current_section:
            sections[current_section] = '\n'.join(current_content).strip()

        # Extract specific elements
        parsed = {
            'sections': sections,
            'skills': self._extract_skills(sections),
            'experiences': self._extract_experiences(sections),
            'projects': self._extract_projects(sections),
            'education': self._extract_education(sections),
            'full_text': content
        }

        return parsed

    def _extract_skills(self, sections: Dict[str, str]) -> List[str]:
        """Extract skills list from sections"""
        skills = []

        # Look in skills, technical skills, core competencies sections
        skill_section_names = ['skills', 'technical skills', 'core competencies', 'expertise']

        for section_name in skill_section_names:
            if section_name in sections:
                content = sections[section_name]
                # Extract from bullet points or comma-separated
                if '•' in content or '-' in content:
                    skills.extend([
                        line.strip('•- ').strip()
                        for line in content.split('\n')
                        if line.strip()
                    ])
                else:
                    skills.extend([
                        skill.strip()
                        for skill in content.split(',')
                        if skill.strip()
                    ])

        return skills

    def _extract_experiences(self, sections: Dict[str, str]) -> List[Dict[str, Any]]:
        """Extract work experiences"""
        experiences = []

        exp_section_names = ['experience', 'work experience', 'professional experience', 'employment']

        for section_name in exp_section_names:
            if section_name in sections:
                content = sections[section_name]
                # Split by job entries (usually separated by blank lines or ### headers)
                entries = re.split(r'\n\n+', content)

                for entry in entries:
                    if entry.strip():
                        bullets = []
                        for line in entry.split('\n'):
                            line = line.strip()
                            if line.startswith(('•', '-', '*')):
                                bullets.append(line.strip('•-* ').strip())

                        # Only add if has bullets or substantive content
                        if bullets or len(entry.strip()) > 20:
                            experiences.append({
                                'full_text': entry.strip(),
                                'bullets': bullets
                            })

        return experiences

    def _extract_projects(self, sections: Dict[str, str]) -> List[str]:
        """Extract projects"""
        projects = []

        if 'projects' in sections:
            content = sections['projects']
            entries = re.split(r'\n\n+', content)
            projects = [entry.strip() for entry in entries if entry.strip()]

        return projects

    def _extract_education(self, sections: Dict[str, str]) -> List[str]:
        """Extract education"""
        education = []

        if 'education' in sections:
            content = sections['education']
            entries = re.split(r'\n\n+', content)
            education = [entry.strip() for entry in entries if entry.strip()]

        return education

    def _generate_summary(self, cv_a: Dict, cv_b: Dict) -> Dict[str, Any]:
        """Generate high-level summary statistics"""
        original_words = len(cv_a['full_text'].split())
        optimized_words = len(cv_b['full_text'].split())
        word_change = optimized_words - original_words

        original_skills = len(cv_a['skills'])
        optimized_skills = len(cv_b['skills'])

        sections_a = set(cv_a['sections'].keys())
        sections_b = set(cv_b['sections'].keys())

        summary = ComparisonSummary(
            original_word_count=original_words,
            optimized_word_count=optimized_words,
            word_count_change=word_change,
            word_count_change_pct=round((word_change / original_words * 100) if original_words > 0 else 0, 1),
            original_skill_count=original_skills,
            optimized_skill_count=optimized_skills,
            skill_count_change=optimized_skills - original_skills,
            sections_added=list(sections_b - sections_a),
            sections_removed=list(sections_a - sections_b),
            bullets_enhanced=self._count_enhanced_bullets(cv_a, cv_b)
        )

        return asdict(summary)

    def _generate_detailed_changes(
        self,
        cv_a: Dict,
        cv_b: Dict,
        job_description: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Generate detailed change list"""
        changes = []

        # Compare each section
        all_sections = set(cv_a['sections'].keys()) | set(cv_b['sections'].keys())

        for section in all_sections:
            section_changes = self._compare_section(
                section,
                cv_a['sections'].get(section, ''),
                cv_b['sections'].get(section, ''),
                job_description
            )
            changes.extend(section_changes)

        return changes

    def _compare_section(
        self,
        section_name: str,
        original: str,
        optimized: str,
        job_description: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Compare a specific section"""
        changes = []

        # Section added
        if not original and optimized:
            changes.append({
                'section': section_name,
                'change_type': 'added',
                'original': '',
                'optimized': optimized,
                'improvements': [{'type': 'section_added'}],
                'keywords_added': []
            })
            return changes

        # Section removed
        if original and not optimized:
            changes.append({
                'section': section_name,
                'change_type': 'removed',
                'original': original,
                'optimized': '',
                'improvements': [{'type': 'section_removed'}],
                'keywords_added': []
            })
            return changes

        # Section modified
        if original != optimized:
            improvements = self._analyze_enhancements(original, optimized)
            keywords = self._find_keywords_added(original, optimized, job_description)

            changes.append({
                'section': section_name,
                'change_type': 'modified',
                'original': original[:200] + '...' if len(original) > 200 else original,
                'optimized': optimized[:200] + '...' if len(optimized) > 200 else optimized,
                'improvements': improvements,
                'keywords_added': keywords,
                'similarity_score': self._calculate_similarity(original, optimized)
            })

        return changes

    def _analyze_enhancements(self, original: str, optimized: str) -> List[Dict[str, Any]]:
        """Analyze what improvements were made"""
        improvements = []

        # Check for quantification
        orig_numbers = re.findall(r'\d+[%+]?', original)
        opt_numbers = re.findall(r'\d+[%+]?', optimized)

        if len(opt_numbers) > len(orig_numbers):
            improvements.append({
                'type': 'quantification',
                'detail': f"Added {len(opt_numbers) - len(orig_numbers)} quantified metrics"
            })

        # Check for action verbs
        orig_verbs = self._extract_action_verbs(original)
        opt_verbs = self._extract_action_verbs(optimized)

        strong_verbs_added = opt_verbs & self.strong_action_verbs - orig_verbs
        if strong_verbs_added:
            improvements.append({
                'type': 'stronger_action_verbs',
                'verbs': list(strong_verbs_added)
            })

        # Check for specificity (length increase)
        if len(optimized.split()) > len(original.split()) * 1.15:
            improvements.append({
                'type': 'added_specificity',
                'detail': f"+{len(optimized.split()) - len(original.split())} words"
            })

        return improvements

    def _extract_action_verbs(self, text: str) -> set:
        """Extract action verbs from text"""
        words = set(word.lower().strip('.,!?;:') for word in text.split())
        return words & (self.strong_action_verbs | self.weak_action_verbs)

    def _find_keywords_added(
        self,
        original: str,
        optimized: str,
        job_description: Optional[str]
    ) -> List[str]:
        """Find keywords added from job description"""
        if not job_description:
            return []

        # Extract potential keywords from job description
        jd_keywords = self._extract_keywords_from_jd(job_description)

        original_lower = original.lower()
        optimized_lower = optimized.lower()

        keywords_added = [
            kw for kw in jd_keywords
            if kw.lower() not in original_lower and kw.lower() in optimized_lower
        ]

        return keywords_added[:5]  # Top 5

    def _extract_keywords_from_jd(self, job_description: str) -> List[str]:
        """Extract important keywords from job description"""
        # Simple extraction - could be enhanced with NLP
        keywords = []

        # Common technical skills and tools
        tech_patterns = [
            r'\b(Python|Java|JavaScript|TypeScript|C\+\+|Go|Rust|Ruby)\b',
            r'\b(React|Vue|Angular|Node\.js|Django|Flask|Spring)\b',
            r'\b(AWS|Azure|GCP|Docker|Kubernetes|Jenkins)\b',
            r'\b(SQL|NoSQL|PostgreSQL|MongoDB|Redis)\b',
            r'\b(Machine Learning|ML|AI|Deep Learning|NLP|Computer Vision)\b',
            r'\b(Agile|Scrum|CI/CD|DevOps|Microservices)\b'
        ]

        for pattern in tech_patterns:
            matches = re.findall(pattern, job_description, re.IGNORECASE)
            keywords.extend(matches)

        return list(set(keywords))[:20]  # Top 20 unique

    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate similarity between two texts"""
        if RAPIDFUZZ_AVAILABLE:
            return fuzz.ratio(text1, text2) / 100.0
        else:
            # Fallback to difflib
            matcher = difflib.SequenceMatcher(None, text1, text2)
            return matcher.ratio()

    def _count_enhanced_bullets(self, cv_a: Dict, cv_b: Dict) -> int:
        """Count how many bullet points were enhanced"""
        original_bullets = []
        for exp in cv_a['experiences']:
            original_bullets.extend(exp['bullets'])

        optimized_bullets = []
        for exp in cv_b['experiences']:
            optimized_bullets.extend(exp['bullets'])

        enhanced = 0
        for opt_bullet in optimized_bullets:
            # Find best match in original
            best_match = self._find_best_match(opt_bullet, original_bullets)
            if best_match:
                # Check if enhanced (longer, more specific, quantified)
                if (len(opt_bullet) > len(best_match) * 1.1 or
                    self._has_numbers(opt_bullet) and not self._has_numbers(best_match)):
                    enhanced += 1

        return enhanced

    def _find_best_match(self, text: str, candidates: List[str]) -> Optional[str]:
        """Find best matching text in candidates"""
        if not candidates:
            return None

        if RAPIDFUZZ_AVAILABLE:
            best_match = max(candidates, key=lambda c: fuzz.ratio(text, c))
            if fuzz.ratio(text, best_match) > 60:
                return best_match
        else:
            best_match = max(candidates, key=lambda c: difflib.SequenceMatcher(None, text, c).ratio())
            if difflib.SequenceMatcher(None, text, best_match).ratio() > 0.6:
                return best_match

        return None

    def _has_numbers(self, text: str) -> bool:
        """Check if text contains numbers"""
        return bool(re.search(r'\d', text))

    def _compare_quality_metrics(self, cv_a_text: str, cv_b_text: str) -> Dict[str, Any]:
        """Compare quality metrics between CVs"""
        metrics = {}

        # ATS compatibility score
        metrics['ats_compatibility'] = {
            'original': self._calculate_ats_score(cv_a_text),
            'optimized': self._calculate_ats_score(cv_b_text)
        }

        # Readability score
        if TEXTSTAT_AVAILABLE:
            metrics['readability'] = {
                'original': round(textstat.flesch_reading_ease(cv_a_text), 1),
                'optimized': round(textstat.flesch_reading_ease(cv_b_text), 1)
            }

        # Action verb density
        metrics['action_verb_density'] = {
            'original': self._calculate_action_verb_density(cv_a_text),
            'optimized': self._calculate_action_verb_density(cv_b_text)
        }

        # Quantification rate
        metrics['quantification_rate'] = {
            'original': self._calculate_quantification_rate(cv_a_text),
            'optimized': self._calculate_quantification_rate(cv_b_text)
        }

        return metrics

    def _calculate_ats_score(self, text: str) -> float:
        """Calculate ATS compatibility score (0-100)"""
        score = 100.0

        # Penalize for special characters
        special_chars = len(re.findall(r'[^\w\s.,;\-:()]', text))
        score -= min(special_chars * 0.5, 20)

        # Reward standard section headers
        standard_sections = ['experience', 'education', 'skills', 'summary']
        for section in standard_sections:
            if section in text.lower():
                score += 2

        # Penalize very long lines (ATS parsing issues)
        long_lines = sum(1 for line in text.split('\n') if len(line) > 100)
        score -= min(long_lines * 0.5, 10)

        return max(0, min(100, round(score, 1)))

    def _calculate_action_verb_density(self, text: str) -> float:
        """Calculate percentage of sentences with action verbs"""
        sentences = re.split(r'[.!?]\s+', text)
        if not sentences:
            return 0.0

        action_sentences = sum(
            1 for sent in sentences
            if any(verb in sent.lower() for verb in self.strong_action_verbs)
        )

        return round(action_sentences / len(sentences) * 100, 1)

    def _calculate_quantification_rate(self, text: str) -> float:
        """Calculate percentage of bullet points with quantification"""
        bullets = [
            line.strip()
            for line in text.split('\n')
            if line.strip().startswith(('•', '-', '*'))
        ]

        if not bullets:
            return 0.0

        quantified = sum(1 for bullet in bullets if re.search(r'\d+[%+]?', bullet))

        return round(quantified / len(bullets) * 100, 1)

    def _generate_comparison_matrix(
        self,
        sources: List[Union[str, Dict]],
        parsed_cvs: List[Dict]
    ) -> Dict[str, Any]:
        """Generate comparison matrix for multiple versions"""
        matrix = {
            'metadata': {
                'comparison_id': self._generate_id(),
                'timestamp': datetime.now().isoformat(),
                'version_count': len(sources)
            },
            'versions': []
        }

        for i, (source, parsed) in enumerate(zip(sources, parsed_cvs)):
            version_info = {
                'index': i,
                'source': self._get_source_info(source),
                'word_count': len(parsed['full_text'].split()),
                'skill_count': len(parsed['skills']),
                'experience_count': len(parsed['experiences']),
                'sections': list(parsed['sections'].keys())
            }
            matrix['versions'].append(version_info)

        # Compare all pairs
        matrix['pairwise_comparisons'] = []
        for i in range(len(parsed_cvs)):
            for j in range(i + 1, len(parsed_cvs)):
                comparison = {
                    'version_a': i,
                    'version_b': j,
                    'similarity': self._calculate_similarity(
                        parsed_cvs[i]['full_text'],
                        parsed_cvs[j]['full_text']
                    )
                }
                matrix['pairwise_comparisons'].append(comparison)

        return matrix

    def _get_source_info(self, source: Union[str, Dict]) -> Dict[str, str]:
        """Get information about source"""
        if isinstance(source, dict):
            return {'type': 'dict', 'info': 'inline content'}
        elif isinstance(source, str):
            path = Path(source)
            if path.exists():
                return {'type': 'file', 'path': str(path)}
            else:
                return {'type': 'version_id', 'id': source}
        return {'type': 'unknown'}

    def _generate_id(self) -> str:
        """Generate unique comparison ID"""
        return f"cmp_{datetime.now().strftime('%Y%m%d_%H%M%S')}"


def generate_text_diff(original: str, optimized: str) -> List[Dict[str, Any]]:
    """
    Generate line-by-line diff using Myers algorithm

    Args:
        original: Original text
        optimized: Optimized text

    Returns:
        List of changes with type and content
    """
    differ = difflib.Differ()
    diff = list(differ.compare(
        original.splitlines(keepends=True),
        optimized.splitlines(keepends=True)
    ))

    changes = []
    for line in diff:
        if line.startswith('+ '):
            changes.append({'type': 'added', 'content': line[2:].rstrip()})
        elif line.startswith('- '):
            changes.append({'type': 'removed', 'content': line[2:].rstrip()})
        elif line.startswith('? '):
            changes.append({'type': 'hint', 'content': line[2:].rstrip()})
        else:
            changes.append({'type': 'unchanged', 'content': line[2:].rstrip()})

    return changes


def compare_skills(original_skills: List[str], optimized_skills: List[str]) -> Dict[str, Any]:
    """
    Compare skills lists with ordering awareness

    Args:
        original_skills: Original skills list
        optimized_skills: Optimized skills list

    Returns:
        Comparison details
    """
    original_set = set(original_skills)
    optimized_set = set(optimized_skills)

    return {
        'added': list(optimized_set - original_set),
        'removed': list(original_set - optimized_set),
        'reordered': original_skills != optimized_skills,
        'original_order': original_skills,
        'optimized_order': optimized_skills,
        'top_5_change': original_skills[:5] != optimized_skills[:5]
    }
