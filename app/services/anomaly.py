import json
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
import numpy as np
from app.models.schemas import AnomalyFinding, Severity, BatchProfile
from app.config import settings


class AnomalyDetector:
    def __init__(self, vendor_id: str, feed_type: str):
        self.vendor_id = vendor_id
        self.feed_type = feed_type
        self.history_file = Path(settings.storage_path) / f"{vendor_id}_{feed_type}_history.json"
    
    def detect_anomalies(self, current_profile: BatchProfile) -> List[AnomalyFinding]:
        findings = []
        
        historical_profiles = self._load_history()
        
        if not historical_profiles:
            findings.append(
                AnomalyFinding(
                    metric_name="first_batch",
                    current_value=current_profile.row_count,
                    severity=Severity.INFO,
                    message="This is the first batch for this vendor/feed combination. No historical baseline available."
                )
            )
            self._save_profile(current_profile)
            return findings
        
        findings.extend(self._check_row_count_anomaly(current_profile, historical_profiles))
        findings.extend(self._check_null_rate_anomalies(current_profile, historical_profiles))
        findings.extend(self._check_distribution_drift(current_profile, historical_profiles))
        
        self._save_profile(current_profile)
        
        return findings
    
    def _check_row_count_anomaly(
        self, 
        current: BatchProfile, 
        history: List[BatchProfile]
    ) -> List[AnomalyFinding]:
        findings = []
        
        historical_counts = [p.row_count for p in history]
        mean_count = np.mean(historical_counts)
        std_count = np.std(historical_counts)
        
        if std_count > 0:
            z_score = (current.row_count - mean_count) / std_count
            
            if abs(z_score) > 3:
                severity = Severity.CRITICAL if abs(z_score) > 5 else Severity.WARNING
                findings.append(
                    AnomalyFinding(
                        metric_name="row_count",
                        current_value=float(current.row_count),
                        historical_mean=float(mean_count),
                        historical_std=float(std_count),
                        z_score=float(z_score),
                        severity=severity,
                        message=f"Row count {current.row_count} is {abs(z_score):.2f} standard deviations from historical mean {mean_count:.0f}"
                    )
                )
        
        return findings
    
    def _check_null_rate_anomalies(
        self, 
        current: BatchProfile, 
        history: List[BatchProfile]
    ) -> List[AnomalyFinding]:
        findings = []
        
        for field, current_null_rate in current.null_rates.items():
            historical_null_rates = []
            for profile in history:
                if field in profile.null_rates:
                    historical_null_rates.append(profile.null_rates[field])
            
            if not historical_null_rates:
                continue
            
            mean_null_rate = np.mean(historical_null_rates)
            std_null_rate = np.std(historical_null_rates)
            
            if std_null_rate > 0:
                z_score = (current_null_rate - mean_null_rate) / std_null_rate
                
                if abs(z_score) > 2 and current_null_rate > 5:
                    severity = Severity.CRITICAL if current_null_rate > 20 else Severity.WARNING
                    findings.append(
                        AnomalyFinding(
                            metric_name=f"null_rate_{field}",
                            current_value=float(current_null_rate),
                            historical_mean=float(mean_null_rate),
                            historical_std=float(std_null_rate),
                            z_score=float(z_score),
                            severity=severity,
                            message=f"Null rate for '{field}' is {current_null_rate:.1f}% (historical: {mean_null_rate:.1f}%, z-score: {z_score:.2f})"
                        )
                    )
        
        return findings
    
    def _check_distribution_drift(
        self, 
        current: BatchProfile, 
        history: List[BatchProfile]
    ) -> List[AnomalyFinding]:
        findings = []
        
        for field, current_unique in current.unique_counts.items():
            historical_uniques = []
            for profile in history:
                if field in profile.unique_counts:
                    historical_uniques.append(profile.unique_counts[field])
            
            if not historical_uniques:
                continue
            
            mean_unique = np.mean(historical_uniques)
            
            if mean_unique > 0:
                change_pct = ((current_unique - mean_unique) / mean_unique) * 100
                
                if abs(change_pct) > 50:
                    severity = Severity.WARNING if abs(change_pct) < 100 else Severity.CRITICAL
                    findings.append(
                        AnomalyFinding(
                            metric_name=f"unique_count_{field}",
                            current_value=float(current_unique),
                            historical_mean=float(mean_unique),
                            severity=severity,
                            message=f"Unique count for '{field}' changed by {change_pct:.1f}% (current: {current_unique}, historical avg: {mean_unique:.0f})"
                        )
                    )
        
        return findings
    
    def _load_history(self) -> List[BatchProfile]:
        if not self.history_file.exists():
            return []
        
        try:
            with open(self.history_file, 'r') as f:
                data = json.load(f)
                return [BatchProfile(**profile) for profile in data]
        except Exception:
            return []
    
    def _save_profile(self, profile: BatchProfile):
        os.makedirs(settings.storage_path, exist_ok=True)
        
        history = self._load_history()
        history.append(profile)
        
        if len(history) > 10:
            history = history[-10:]
        
        with open(self.history_file, 'w') as f:
            json.dump([p.model_dump() for p in history], f, indent=2)
