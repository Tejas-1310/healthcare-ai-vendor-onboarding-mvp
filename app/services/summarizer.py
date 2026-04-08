from typing import List
from app.models.schemas import (
    ValidationFinding,
    AnomalyFinding,
    BatchProfile,
    Severity,
)


class QASummarizer:
    @staticmethod
    def generate_summary(
        validation_findings: List[ValidationFinding],
        anomaly_findings: List[AnomalyFinding],
        profile: BatchProfile
    ) -> str:
        critical_validations = [f for f in validation_findings if f.severity == Severity.CRITICAL]
        warning_validations = [f for f in validation_findings if f.severity == Severity.WARNING]
        
        critical_anomalies = [f for f in anomaly_findings if f.severity == Severity.CRITICAL]
        warning_anomalies = [f for f in anomaly_findings if f.severity == Severity.WARNING]
        
        total_critical = len(critical_validations) + len(critical_anomalies)
        total_warnings = len(warning_validations) + len(warning_anomalies)
        
        summary_parts = []
        
        summary_parts.append(f"Batch contains {profile.row_count} records across {profile.column_count} fields.")
        
        if total_critical == 0 and total_warnings == 0:
            summary_parts.append("✓ All validation checks passed. No critical issues or warnings detected.")
            summary_parts.append("Batch is approved for onboarding.")
            return " ".join(summary_parts)
        
        summary_parts.append(f"Found {total_critical} critical issues and {total_warnings} warnings.")
        
        if critical_validations:
            summary_parts.append("\n\nCritical Validation Issues:")
            for finding in critical_validations[:3]:
                summary_parts.append(f"  • {finding.message}")
            if len(critical_validations) > 3:
                summary_parts.append(f"  • ... and {len(critical_validations) - 3} more")
        
        if warning_validations:
            summary_parts.append("\n\nValidation Warnings:")
            for finding in warning_validations[:3]:
                summary_parts.append(f"  • {finding.message}")
            if len(warning_validations) > 3:
                summary_parts.append(f"  • ... and {len(warning_validations) - 3} more")
        
        if critical_anomalies:
            summary_parts.append("\n\nCritical Anomalies Detected:")
            for finding in critical_anomalies[:3]:
                summary_parts.append(f"  • {finding.message}")
        
        if warning_anomalies:
            summary_parts.append("\n\nAnomaly Warnings:")
            for finding in warning_anomalies[:2]:
                summary_parts.append(f"  • {finding.message}")
        
        if total_critical > 0:
            summary_parts.append("\n\n⚠ Recommendation: REJECT batch and request vendor remediation.")
            summary_parts.append("Critical issues must be resolved before production onboarding.")
        elif total_warnings > 5:
            summary_parts.append("\n\n⚠ Recommendation: REVIEW REQUIRED before approval.")
            summary_parts.append("Multiple warnings detected. Manual QA analyst review recommended.")
        else:
            summary_parts.append("\n\n✓ Recommendation: APPROVE with minor warnings noted.")
            summary_parts.append("Warnings should be monitored but do not block onboarding.")
        
        return " ".join(summary_parts)
    
    @staticmethod
    def determine_status(
        validation_findings: List[ValidationFinding],
        anomaly_findings: List[AnomalyFinding]
    ) -> str:
        critical_count = sum(
            1 for f in validation_findings + anomaly_findings 
            if f.severity == Severity.CRITICAL
        )
        warning_count = sum(
            1 for f in validation_findings + anomaly_findings 
            if f.severity == Severity.WARNING
        )
        
        if critical_count > 0:
            return "rejected"
        elif warning_count > 5:
            return "review_required"
        else:
            return "approved"
