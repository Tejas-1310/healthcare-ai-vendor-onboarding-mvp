import re
from datetime import datetime
from typing import List, Dict, Any
import pandas as pd
from app.models.schemas import (
    VendorContract,
    ValidationFinding,
    Severity,
    FieldType,
)


class ValidationEngine:
    def __init__(self, contract: VendorContract):
        self.contract = contract
        self.findings: List[ValidationFinding] = []
    
    def validate_batch(self, records: List[Dict[str, Any]]) -> List[ValidationFinding]:
        self.findings = []
        
        if not records:
            self.findings.append(
                ValidationFinding(
                    rule_id="EMPTY_BATCH",
                    severity=Severity.CRITICAL,
                    message="Batch contains no records"
                )
            )
            return self.findings
        
        df = pd.DataFrame(records)
        
        self._validate_schema(df)
        self._validate_required_fields(df)
        self._validate_data_types(df)
        self._validate_allowed_values(df)
        self._validate_ranges(df)
        self._validate_patterns(df)
        self._validate_business_rules(df)
        self._validate_duplicates(df)
        
        return self.findings
    
    def _validate_schema(self, df: pd.DataFrame):
        expected_fields = {field.name for field in self.contract.fields}
        actual_fields = set(df.columns)
        
        missing = expected_fields - actual_fields
        extra = actual_fields - expected_fields
        
        for field in missing:
            field_def = next((f for f in self.contract.fields if f.name == field), None)
            if field_def and field_def.required:
                self.findings.append(
                    ValidationFinding(
                        rule_id="MISSING_COLUMN",
                        severity=Severity.CRITICAL,
                        field=field,
                        message=f"Required column '{field}' is missing from batch"
                    )
                )
        
        for field in extra:
            self.findings.append(
                ValidationFinding(
                    rule_id="EXTRA_COLUMN",
                    severity=Severity.INFO,
                    field=field,
                    message=f"Unexpected column '{field}' found in batch"
                )
            )
    
    def _validate_required_fields(self, df: pd.DataFrame):
        for field_def in self.contract.fields:
            if field_def.required and field_def.name in df.columns:
                null_mask = df[field_def.name].isna()
                null_count = null_mask.sum()
                
                if null_count > 0:
                    null_rows = df[null_mask].index.tolist()[:5]
                    self.findings.append(
                        ValidationFinding(
                            rule_id="NULL_REQUIRED_FIELD",
                            severity=Severity.CRITICAL,
                            field=field_def.name,
                            message=f"Required field '{field_def.name}' has {null_count} null values (sample rows: {null_rows})"
                        )
                    )
    
    def _validate_data_types(self, df: pd.DataFrame):
        for field_def in self.contract.fields:
            if field_def.name not in df.columns:
                continue
            
            col = df[field_def.name].dropna()
            if len(col) == 0:
                continue
            
            if field_def.field_type == FieldType.INTEGER:
                try:
                    pd.to_numeric(col, errors='raise')
                except:
                    invalid_count = len(col) - pd.to_numeric(col, errors='coerce').notna().sum()
                    self.findings.append(
                        ValidationFinding(
                            rule_id="INVALID_TYPE",
                            severity=Severity.CRITICAL,
                            field=field_def.name,
                            message=f"Field '{field_def.name}' has {invalid_count} non-integer values"
                        )
                    )
            
            elif field_def.field_type == FieldType.FLOAT:
                try:
                    pd.to_numeric(col, errors='raise')
                except:
                    invalid_count = len(col) - pd.to_numeric(col, errors='coerce').notna().sum()
                    self.findings.append(
                        ValidationFinding(
                            rule_id="INVALID_TYPE",
                            severity=Severity.CRITICAL,
                            field=field_def.name,
                            message=f"Field '{field_def.name}' has {invalid_count} non-numeric values"
                        )
                    )
            
            elif field_def.field_type == FieldType.DATE:
                try:
                    pd.to_datetime(col, errors='raise')
                except:
                    invalid_count = len(col) - pd.to_datetime(col, errors='coerce').notna().sum()
                    self.findings.append(
                        ValidationFinding(
                            rule_id="INVALID_TYPE",
                            severity=Severity.CRITICAL,
                            field=field_def.name,
                            message=f"Field '{field_def.name}' has {invalid_count} invalid date values"
                        )
                    )
    
    def _validate_allowed_values(self, df: pd.DataFrame):
        for field_def in self.contract.fields:
            if field_def.name not in df.columns or not field_def.allowed_values:
                continue
            
            col = df[field_def.name].dropna()
            invalid_mask = ~col.isin(field_def.allowed_values)
            invalid_count = invalid_mask.sum()
            
            if invalid_count > 0:
                invalid_values = col[invalid_mask].unique()[:5].tolist()
                self.findings.append(
                    ValidationFinding(
                        rule_id="INVALID_VALUE",
                        severity=Severity.CRITICAL,
                        field=field_def.name,
                        message=f"Field '{field_def.name}' has {invalid_count} invalid values (sample: {invalid_values})",
                        expected_value=field_def.allowed_values
                    )
                )
    
    def _validate_ranges(self, df: pd.DataFrame):
        for field_def in self.contract.fields:
            if field_def.name not in df.columns:
                continue
            
            col = pd.to_numeric(df[field_def.name], errors='coerce').dropna()
            
            if field_def.min_value is not None:
                below_min = (col < field_def.min_value).sum()
                if below_min > 0:
                    self.findings.append(
                        ValidationFinding(
                            rule_id="VALUE_BELOW_MIN",
                            severity=Severity.WARNING,
                            field=field_def.name,
                            message=f"Field '{field_def.name}' has {below_min} values below minimum {field_def.min_value}"
                        )
                    )
            
            if field_def.max_value is not None:
                above_max = (col > field_def.max_value).sum()
                if above_max > 0:
                    self.findings.append(
                        ValidationFinding(
                            rule_id="VALUE_ABOVE_MAX",
                            severity=Severity.WARNING,
                            field=field_def.name,
                            message=f"Field '{field_def.name}' has {above_max} values above maximum {field_def.max_value}"
                        )
                    )
    
    def _validate_patterns(self, df: pd.DataFrame):
        for field_def in self.contract.fields:
            if field_def.name not in df.columns or not field_def.pattern:
                continue
            
            col = df[field_def.name].dropna().astype(str)
            pattern = re.compile(field_def.pattern)
            invalid_mask = ~col.apply(lambda x: bool(pattern.match(x)))
            invalid_count = invalid_mask.sum()
            
            if invalid_count > 0:
                invalid_samples = col[invalid_mask].head(3).tolist()
                self.findings.append(
                    ValidationFinding(
                        rule_id="PATTERN_MISMATCH",
                        severity=Severity.WARNING,
                        field=field_def.name,
                        message=f"Field '{field_def.name}' has {invalid_count} values not matching pattern '{field_def.pattern}' (sample: {invalid_samples})"
                    )
                )
    
    def _validate_business_rules(self, df: pd.DataFrame):
        for rule in self.contract.business_rules:
            if rule.rule_type == "cross_field":
                self._validate_cross_field_rule(df, rule)
    
    def _validate_cross_field_rule(self, df: pd.DataFrame, rule):
        if "admit_date" in rule.fields and "discharge_date" in rule.fields:
            if "admit_date" in df.columns and "discharge_date" in df.columns:
                admit = pd.to_datetime(df["admit_date"], errors='coerce')
                discharge = pd.to_datetime(df["discharge_date"], errors='coerce')
                
                invalid_mask = (admit.notna()) & (discharge.notna()) & (admit > discharge)
                invalid_count = invalid_mask.sum()
                
                if invalid_count > 0:
                    self.findings.append(
                        ValidationFinding(
                            rule_id=rule.rule_id,
                            severity=rule.severity,
                            message=f"{rule.description}: {invalid_count} violations found"
                        )
                    )
    
    def _validate_duplicates(self, df: pd.DataFrame):
        if not self.contract.primary_keys:
            return
        
        available_keys = [k for k in self.contract.primary_keys if k in df.columns]
        if not available_keys:
            return
        
        duplicates = df.duplicated(subset=available_keys, keep=False)
        dup_count = duplicates.sum()
        
        if dup_count > 0:
            self.findings.append(
                ValidationFinding(
                    rule_id="DUPLICATE_RECORDS",
                    severity=Severity.CRITICAL,
                    message=f"Found {dup_count} duplicate records based on primary keys {available_keys}"
                )
            )
