"""
CV Version Manager - Track and manage CV versions

Simplified MVP - Core version tracking functionality
"""

import sqlite3
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional


class CVVersionManager:
    """
    Manages CV versions with SQLite storage

    Features:
    - Save CV versions with metadata
    - List/filter versions
    - Retrieve specific versions
    - Delete versions
    """

    def __init__(self, storage_dir: str = "cv_versions"):
        """
        Initialize version manager

        Args:
            storage_dir: Directory for storing versions and database
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)

        self.db_path = self.storage_dir / "versions.db"
        self.files_dir = self.storage_dir / "files"
        self.files_dir.mkdir(parents=True, exist_ok=True)

        self._init_database()

    def _init_database(self):
        """Initialize SQLite database with schema"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Create versions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS versions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                version_id TEXT UNIQUE NOT NULL,
                company TEXT,
                role TEXT,
                created_at TEXT NOT NULL,
                match_score TEXT,
                job_description TEXT,
                optimization_strategy TEXT,
                template TEXT,
                format_style TEXT,
                markdown_path TEXT NOT NULL,
                pdf_path TEXT,
                docx_path TEXT,
                tags TEXT,
                notes TEXT,
                metadata TEXT
            )
        """)

        # Create indices for common queries
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_company ON versions(company)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_role ON versions(role)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_created_at ON versions(created_at)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_version_id ON versions(version_id)")

        conn.commit()
        conn.close()

    def save_version(
        self,
        markdown_content: str,
        company: str,
        role: str,
        job_description: str,
        match_score: Optional[str] = None,
        optimization_strategy: Optional[str] = None,
        template: str = "professional",
        format_style: str = "professional",
        pdf_path: Optional[str] = None,
        docx_path: Optional[str] = None,
        tags: Optional[List[str]] = None,
        notes: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> str:
        """
        Save a new CV version

        Args:
            markdown_content: CV content in markdown
            company: Target company name
            role: Target role/position
            job_description: Job description text
            match_score: Match score from analysis
            optimization_strategy: Strategy used
            template: Export template used
            format_style: CV style used
            pdf_path: Path to PDF version (optional)
            docx_path: Path to DOCX version (optional)
            tags: List of tags for categorization
            notes: User notes about this version
            metadata: Additional metadata dictionary

        Returns:
            version_id: Unique version identifier
        """
        # Generate version ID
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        company_slug = self._slugify(company)
        role_slug = self._slugify(role)
        version_id = f"v_{timestamp}_{company_slug}_{role_slug}"

        # Save markdown file
        markdown_filename = f"{version_id}.md"
        markdown_path = self.files_dir / markdown_filename
        with open(markdown_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)

        # Copy PDF if provided
        saved_pdf_path = None
        if pdf_path and Path(pdf_path).exists():
            pdf_filename = f"{version_id}.pdf"
            saved_pdf_path = self.files_dir / pdf_filename
            shutil.copy2(pdf_path, saved_pdf_path)
            saved_pdf_path = str(saved_pdf_path)

        # Copy DOCX if provided
        saved_docx_path = None
        if docx_path and Path(docx_path).exists():
            docx_filename = f"{version_id}.docx"
            saved_docx_path = self.files_dir / docx_filename
            shutil.copy2(docx_path, saved_docx_path)
            saved_docx_path = str(saved_docx_path)

        # Insert into database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO versions (
                version_id, company, role, created_at, match_score,
                job_description, optimization_strategy, template, format_style,
                markdown_path, pdf_path, docx_path, tags, notes, metadata
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            version_id,
            company,
            role,
            datetime.now().isoformat(),
            match_score,
            job_description,
            optimization_strategy,
            template,
            format_style,
            str(markdown_path),
            saved_pdf_path,
            saved_docx_path,
            json.dumps(tags) if tags else None,
            notes,
            json.dumps(metadata) if metadata else None
        ))

        conn.commit()
        conn.close()

        return version_id

    def list_versions(
        self,
        company: Optional[str] = None,
        role: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """
        List CV versions with optional filtering

        Args:
            company: Filter by company (partial match)
            role: Filter by role (partial match)
            limit: Maximum number of results
            offset: Offset for pagination

        Returns:
            List of version dictionaries
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        query = "SELECT * FROM versions WHERE 1=1"
        params = []

        if company:
            query += " AND company LIKE ?"
            params.append(f"%{company}%")

        if role:
            query += " AND role LIKE ?"
            params.append(f"%{role}%")

        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, offset])

        cursor.execute(query, params)
        rows = cursor.fetchall()

        versions = []
        for row in rows:
            version = dict(row)
            # Parse JSON fields
            if version['tags']:
                version['tags'] = json.loads(version['tags'])
            if version['metadata']:
                version['metadata'] = json.loads(version['metadata'])
            versions.append(version)

        conn.close()
        return versions

    def get_version(self, version_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific version by ID

        Args:
            version_id: Version identifier

        Returns:
            Version dictionary or None if not found
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM versions WHERE version_id = ?", (version_id,))
        row = cursor.fetchone()

        if not row:
            conn.close()
            return None

        version = dict(row)

        # Parse JSON fields
        if version['tags']:
            version['tags'] = json.loads(version['tags'])
        if version['metadata']:
            version['metadata'] = json.loads(version['metadata'])

        # Load markdown content
        if version['markdown_path'] and Path(version['markdown_path']).exists():
            with open(version['markdown_path'], 'r', encoding='utf-8') as f:
                version['markdown_content'] = f.read()

        conn.close()
        return version

    def delete_version(self, version_id: str) -> bool:
        """
        Delete a version

        Args:
            version_id: Version identifier

        Returns:
            True if deleted, False if not found
        """
        # Get version to find file paths
        version = self.get_version(version_id)
        if not version:
            return False

        # Delete files
        for path_key in ['markdown_path', 'pdf_path', 'docx_path']:
            path = version.get(path_key)
            if path and Path(path).exists():
                Path(path).unlink()

        # Delete from database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM versions WHERE version_id = ?", (version_id,))
        conn.commit()
        conn.close()

        return True

    def get_statistics(self) -> Dict[str, Any]:
        """
        Get basic statistics about saved versions

        Returns:
            Statistics dictionary
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Total versions
        cursor.execute("SELECT COUNT(*) FROM versions")
        total = cursor.fetchone()[0]

        # Versions by company
        cursor.execute("""
            SELECT company, COUNT(*) as count
            FROM versions
            WHERE company IS NOT NULL
            GROUP BY company
            ORDER BY count DESC
            LIMIT 10
        """)
        top_companies = [{"company": row[0], "count": row[1]} for row in cursor.fetchall()]

        # Versions by role
        cursor.execute("""
            SELECT role, COUNT(*) as count
            FROM versions
            WHERE role IS NOT NULL
            GROUP BY role
            ORDER BY count DESC
            LIMIT 10
        """)
        top_roles = [{"role": row[0], "count": row[1]} for row in cursor.fetchall()]

        # Recent versions
        cursor.execute("""
            SELECT version_id, company, role, created_at
            FROM versions
            ORDER BY created_at DESC
            LIMIT 5
        """)
        recent = [
            {
                "version_id": row[0],
                "company": row[1],
                "role": row[2],
                "created_at": row[3]
            }
            for row in cursor.fetchall()
        ]

        conn.close()

        return {
            "total_versions": total,
            "top_companies": top_companies,
            "top_roles": top_roles,
            "recent_versions": recent
        }

    def export_version(
        self,
        version_id: str,
        export_dir: str,
        include_metadata: bool = True
    ) -> Dict[str, str]:
        """
        Export a version to a directory

        Args:
            version_id: Version to export
            export_dir: Target directory
            include_metadata: Include metadata JSON file

        Returns:
            Dictionary of exported file paths
        """
        version = self.get_version(version_id)
        if not version:
            raise ValueError(f"Version not found: {version_id}")

        export_path = Path(export_dir)
        export_path.mkdir(parents=True, exist_ok=True)

        exported_files = {}

        # Copy markdown
        if version['markdown_path'] and Path(version['markdown_path']).exists():
            dest = export_path / Path(version['markdown_path']).name
            shutil.copy2(version['markdown_path'], dest)
            exported_files['markdown'] = str(dest)

        # Copy PDF
        if version['pdf_path'] and Path(version['pdf_path']).exists():
            dest = export_path / Path(version['pdf_path']).name
            shutil.copy2(version['pdf_path'], dest)
            exported_files['pdf'] = str(dest)

        # Copy DOCX
        if version['docx_path'] and Path(version['docx_path']).exists():
            dest = export_path / Path(version['docx_path']).name
            shutil.copy2(version['docx_path'], dest)
            exported_files['docx'] = str(dest)

        # Export metadata
        if include_metadata:
            metadata_path = export_path / f"{version_id}_metadata.json"
            # Remove content to keep metadata file small
            export_data = {k: v for k, v in version.items() if k != 'markdown_content'}
            with open(metadata_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2)
            exported_files['metadata'] = str(metadata_path)

        return exported_files

    def _slugify(self, text: str) -> str:
        """Convert text to filesystem-safe slug"""
        import re
        # Convert to lowercase
        text = text.lower()
        # Replace spaces and special chars with underscore
        text = re.sub(r'[^\w\s-]', '', text)
        text = re.sub(r'[-\s]+', '_', text)
        # Limit length
        return text[:50].strip('_')
