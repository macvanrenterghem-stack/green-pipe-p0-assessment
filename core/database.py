"""
Database operations for the Merchant Data Quality Assessment application
Uses SQLite for storing assessment history and results
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Any
from contextlib import contextmanager

from core.models import (
    Assessment, ValidationResult, DataQualityIssue,
    AssessmentSummary, OverallResult, ValidationStatus
)
import config


class AssessmentDatabase:
    """Manages all database operations for assessments"""

    def __init__(self, db_path: Path = config.DB_PATH):
        self.db_path = db_path
        self._init_database()

    @contextmanager
    def _get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def _init_database(self):
        """Initialize database schema"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Create assessments table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS assessments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    assessment_id TEXT UNIQUE NOT NULL,
                    merchant_name TEXT NOT NULL,
                    merchant_id TEXT,
                    integration_type TEXT NOT NULL,
                    vertical TEXT,
                    epm_name TEXT NOT NULL,
                    epm_email TEXT NOT NULL,
                    upload_filename TEXT NOT NULL,
                    total_skus INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    status TEXT DEFAULT 'completed',
                    overall_result TEXT,
                    notes TEXT
                )
            """)

            # Create indexes for assessments
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_merchant_name
                ON assessments(merchant_name)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_epm_name
                ON assessments(epm_name)
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_created_at
                ON assessments(created_at DESC)
            """)

            # Create column_mappings table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS column_mappings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    assessment_id TEXT NOT NULL,
                    merchant_column TEXT NOT NULL,
                    doordash_field TEXT NOT NULL,
                    FOREIGN KEY (assessment_id) REFERENCES assessments(assessment_id)
                )
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_assessment_mapping
                ON column_mappings(assessment_id)
            """)

            # Create validation_results table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS validation_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    assessment_id TEXT NOT NULL,
                    attribute_name TEXT NOT NULL,
                    attribute_display_name TEXT NOT NULL,
                    required_type TEXT NOT NULL,
                    min_coverage_pct REAL,
                    actual_coverage_pct REAL NOT NULL,
                    skus_with_data INTEGER NOT NULL,
                    skus_missing_data INTEGER NOT NULL,
                    duplicate_count INTEGER DEFAULT 0,
                    validation_status TEXT NOT NULL,
                    issues_found TEXT,
                    recommendations TEXT,
                    FOREIGN KEY (assessment_id) REFERENCES assessments(assessment_id)
                )
            """)
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_assessment_validation
                ON validation_results(assessment_id)
            """)

            # Create data_quality_issues table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS data_quality_issues (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    assessment_id TEXT NOT NULL,
                    attribute_name TEXT NOT NULL,
                    issue_type TEXT NOT NULL,
                    sample_value TEXT,
                    affected_sku_count INTEGER,
                    severity TEXT NOT NULL,
                    FOREIGN KEY (assessment_id) REFERENCES assessments(assessment_id)
                )
            """)

    def create_assessment(self, assessment: Assessment) -> str:
        """
        Create a new assessment record
        Returns the assessment_id
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Insert main assessment record
            cursor.execute("""
                INSERT INTO assessments (
                    assessment_id, merchant_name, merchant_id, integration_type,
                    vertical, epm_name, epm_email, upload_filename, total_skus,
                    created_at, updated_at, status, overall_result, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                assessment.assessment_id,
                assessment.merchant_name,
                assessment.merchant_id,
                assessment.integration_type.value,
                assessment.vertical,
                assessment.epm_name,
                assessment.epm_email,
                assessment.upload_filename,
                assessment.total_skus,
                assessment.created_at.isoformat(),
                assessment.updated_at.isoformat(),
                assessment.status,
                assessment.overall_result.value if assessment.overall_result else None,
                assessment.notes
            ))

            # Insert column mappings
            if assessment.column_mappings:
                for doordash_field, merchant_column in assessment.column_mappings.items():
                    cursor.execute("""
                        INSERT INTO column_mappings (
                            assessment_id, merchant_column, doordash_field
                        ) VALUES (?, ?, ?)
                    """, (assessment.assessment_id, merchant_column, doordash_field))

            # Insert validation results
            if assessment.validation_results:
                for result in assessment.validation_results:
                    cursor.execute("""
                        INSERT INTO validation_results (
                            assessment_id, attribute_name, attribute_display_name,
                            required_type, min_coverage_pct, actual_coverage_pct,
                            skus_with_data, skus_missing_data, duplicate_count,
                            validation_status, issues_found, recommendations
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        assessment.assessment_id,
                        result.attribute_name,
                        result.attribute_display_name,
                        result.required_type,
                        result.min_coverage_pct,
                        result.actual_coverage_pct,
                        result.skus_with_data,
                        result.skus_missing_data,
                        result.duplicate_count,
                        result.validation_status.value,
                        "|".join(result.issues_found),
                        "|".join(result.recommendations)
                    ))

            # Insert data quality issues
            if assessment.data_quality_issues:
                for issue in assessment.data_quality_issues:
                    cursor.execute("""
                        INSERT INTO data_quality_issues (
                            assessment_id, attribute_name, issue_type,
                            sample_value, affected_sku_count, severity
                        ) VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        assessment.assessment_id,
                        issue.attribute_name,
                        issue.issue_type,
                        issue.sample_value,
                        issue.affected_sku_count,
                        issue.severity
                    ))

            return assessment.assessment_id

    def get_assessment(self, assessment_id: str) -> Optional[Assessment]:
        """Get a complete assessment record by ID"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Get main assessment
            cursor.execute("""
                SELECT * FROM assessments WHERE assessment_id = ?
            """, (assessment_id,))
            row = cursor.fetchone()

            if not row:
                return None

            # Convert row to dict
            assessment_data = dict(row)

            # Get column mappings
            cursor.execute("""
                SELECT merchant_column, doordash_field
                FROM column_mappings
                WHERE assessment_id = ?
            """, (assessment_id,))
            column_mappings = {row['doordash_field']: row['merchant_column']
                              for row in cursor.fetchall()}
            assessment_data['column_mappings'] = column_mappings

            # Get validation results
            cursor.execute("""
                SELECT * FROM validation_results WHERE assessment_id = ?
            """, (assessment_id,))
            validation_results = []
            for row in cursor.fetchall():
                validation_results.append(ValidationResult(
                    attribute_name=row['attribute_name'],
                    attribute_display_name=row['attribute_display_name'],
                    required_type=row['required_type'],
                    min_coverage_pct=row['min_coverage_pct'],
                    actual_coverage_pct=row['actual_coverage_pct'],
                    skus_with_data=row['skus_with_data'],
                    skus_missing_data=row['skus_missing_data'],
                    duplicate_count=row['duplicate_count'],
                    validation_status=ValidationStatus(row['validation_status']),
                    issues_found=row['issues_found'].split('|') if row['issues_found'] else [],
                    recommendations=row['recommendations'].split('|') if row['recommendations'] else []
                ))
            assessment_data['validation_results'] = validation_results

            # Get data quality issues
            cursor.execute("""
                SELECT * FROM data_quality_issues WHERE assessment_id = ?
            """, (assessment_id,))
            data_quality_issues = []
            for row in cursor.fetchall():
                data_quality_issues.append(DataQualityIssue(
                    attribute_name=row['attribute_name'],
                    issue_type=row['issue_type'],
                    sample_value=row['sample_value'],
                    affected_sku_count=row['affected_sku_count'],
                    severity=row['severity']
                ))
            assessment_data['data_quality_issues'] = data_quality_issues

            # Convert datetime strings back to datetime objects
            assessment_data['created_at'] = datetime.fromisoformat(assessment_data['created_at'])
            assessment_data['updated_at'] = datetime.fromisoformat(assessment_data['updated_at'])

            # Convert overall_result string to enum
            if assessment_data['overall_result']:
                assessment_data['overall_result'] = OverallResult(assessment_data['overall_result'])

            return Assessment(**assessment_data)

    def list_assessments(
        self,
        merchant_name: Optional[str] = None,
        epm_name: Optional[str] = None,
        integration_type: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[AssessmentSummary]:
        """List assessments with optional filters"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            query = """
                SELECT assessment_id, merchant_name, integration_type, vertical,
                       epm_name, created_at, overall_result, total_skus
                FROM assessments
                WHERE 1=1
            """
            params = []

            if merchant_name:
                query += " AND merchant_name LIKE ?"
                params.append(f"%{merchant_name}%")

            if epm_name:
                query += " AND epm_name LIKE ?"
                params.append(f"%{epm_name}%")

            if integration_type:
                query += " AND integration_type = ?"
                params.append(integration_type)

            query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
            params.extend([limit, offset])

            cursor.execute(query, params)

            summaries = []
            for row in cursor.fetchall():
                summaries.append(AssessmentSummary(
                    assessment_id=row['assessment_id'],
                    merchant_name=row['merchant_name'],
                    integration_type=row['integration_type'],
                    vertical=row['vertical'],
                    epm_name=row['epm_name'],
                    created_at=datetime.fromisoformat(row['created_at']),
                    overall_result=row['overall_result'],
                    total_skus=row['total_skus']
                ))

            return summaries

    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Get statistics for manager dashboard"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Total assessments this month
            cursor.execute("""
                SELECT COUNT(*) as count
                FROM assessments
                WHERE strftime('%Y-%m', created_at) = strftime('%Y-%m', 'now')
            """)
            total_this_month = cursor.fetchone()['count']

            # Pass/fail rate
            cursor.execute("""
                SELECT overall_result, COUNT(*) as count
                FROM assessments
                WHERE overall_result IS NOT NULL
                GROUP BY overall_result
            """)
            result_counts = {row['overall_result']: row['count']
                           for row in cursor.fetchall()}

            # Top issues
            cursor.execute("""
                SELECT attribute_name, COUNT(*) as count
                FROM data_quality_issues
                GROUP BY attribute_name
                ORDER BY count DESC
                LIMIT 5
            """)
            top_issues = [{"attribute": row['attribute_name'], "count": row['count']}
                         for row in cursor.fetchall()]

            # Assessments over time (last 30 days)
            cursor.execute("""
                SELECT DATE(created_at) as date, COUNT(*) as count
                FROM assessments
                WHERE created_at >= datetime('now', '-30 days')
                GROUP BY DATE(created_at)
                ORDER BY date
            """)
            assessments_over_time = [{"date": row['date'], "count": row['count']}
                                    for row in cursor.fetchall()]

            return {
                "total_this_month": total_this_month,
                "result_counts": result_counts,
                "top_issues": top_issues,
                "assessments_over_time": assessments_over_time
            }

    def delete_assessment(self, assessment_id: str) -> bool:
        """Delete an assessment and all related records"""
        with self._get_connection() as conn:
            cursor = conn.cursor()

            # Delete related records first (foreign key constraints)
            cursor.execute("DELETE FROM column_mappings WHERE assessment_id = ?", (assessment_id,))
            cursor.execute("DELETE FROM validation_results WHERE assessment_id = ?", (assessment_id,))
            cursor.execute("DELETE FROM data_quality_issues WHERE assessment_id = ?", (assessment_id,))

            # Delete main assessment
            cursor.execute("DELETE FROM assessments WHERE assessment_id = ?", (assessment_id,))

            return cursor.rowcount > 0
