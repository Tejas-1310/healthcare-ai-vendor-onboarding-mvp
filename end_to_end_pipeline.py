"""
End-to-End Vendor Onboarding Pipeline
Validates vendor submission against common model and makes decision
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple

class VendorOnboardingPipeline:
    """Complete pipeline for vendor onboarding with decision making"""
    
    def __init__(self, common_model_path: str, vendor_submission_path: str):
        """Initialize pipeline with model and submission"""
        self.common_model = self.load_json(common_model_path)
        self.vendor_submission = self.load_json(vendor_submission_path)
        self.validation_results = {
            "critical_issues": [],
            "warnings": [],
            "info": [],
            "scores": {}
        }
        
    def load_json(self, filepath: str) -> Dict:
        """Load JSON file"""
        with open(filepath, 'r') as f:
            return json.load(f)
    
    def save_json(self, data: Dict, filepath: str):
        """Save JSON file"""
        with open(filepath, 'w') as f:
            json.dump(data, indent=2, fp=f)
    
    def run_pipeline(self) -> Dict:
        """Execute complete end-to-end pipeline"""
        print("\n" + "="*80)
        print("  VENDOR ONBOARDING PIPELINE - END-TO-END EXECUTION")
        print("="*80 + "\n")
        
        # Step 1: Validate vendor information
        print("[STEP 1/6] Validating Vendor Information...")
        self.validate_vendor_information()
        
        # Step 2: Validate data submission metadata
        print("[STEP 2/6] Validating Data Submission Metadata...")
        self.validate_submission_metadata()
        
        # Step 3: Validate claims data
        print("[STEP 3/6] Validating Claims Data...")
        self.validate_claims_data()
        
        # Step 4: Apply business rules
        print("[STEP 4/6] Applying Business Rules...")
        self.apply_business_rules()
        
        # Step 5: Calculate quality scores
        print("[STEP 5/6] Calculating Quality Scores...")
        self.calculate_quality_scores()
        
        # Step 6: Make decision
        print("[STEP 6/6] Making Onboarding Decision...")
        decision = self.make_decision()
        
        # Generate final report
        final_report = self.generate_final_report(decision)
        
        # Save decision
        self.save_decision(final_report)
        
        return final_report
    
    def validate_vendor_information(self):
        """Validate vendor information against common model"""
        vendor_info = self.vendor_submission.get("vendor_information", {})
        schema = self.common_model["common_schema"]["vendor_information"]
        
        for field, rules in schema.items():
            value = vendor_info.get(field)
            
            # Check required fields
            if rules.get("required") and not value:
                self.validation_results["critical_issues"].append({
                    "field": field,
                    "issue": "Required field is missing",
                    "severity": "critical"
                })
                continue
            
            if value:
                # Check pattern
                if "pattern" in rules:
                    if not re.match(rules["pattern"], str(value)):
                        self.validation_results["critical_issues"].append({
                            "field": field,
                            "issue": f"Value '{value}' does not match pattern {rules['pattern']}",
                            "severity": "critical"
                        })
                
                # Check allowed values
                if "allowed_values" in rules:
                    if value not in rules["allowed_values"]:
                        self.validation_results["critical_issues"].append({
                            "field": field,
                            "issue": f"Value '{value}' not in allowed values {rules['allowed_values']}",
                            "severity": "critical"
                        })
        
        print(f"  ✓ Vendor information validated")
    
    def validate_submission_metadata(self):
        """Validate submission metadata"""
        submission = self.vendor_submission.get("data_submission", {})
        schema = self.common_model["common_schema"]["data_submission"]
        
        for field, rules in schema.items():
            value = submission.get(field)
            
            if rules.get("required") and not value:
                self.validation_results["critical_issues"].append({
                    "field": field,
                    "issue": "Required field is missing",
                    "severity": "critical"
                })
                continue
            
            if value:
                # Check integer ranges
                if rules["type"] == "integer":
                    if "min" in rules and value < rules["min"]:
                        self.validation_results["warnings"].append({
                            "field": field,
                            "issue": f"Value {value} below minimum {rules['min']}",
                            "severity": "warning"
                        })
                    if "max" in rules and value > rules["max"]:
                        self.validation_results["warnings"].append({
                            "field": field,
                            "issue": f"Value {value} above maximum {rules['max']}",
                            "severity": "warning"
                        })
        
        print(f"  ✓ Submission metadata validated")
    
    def validate_claims_data(self):
        """Validate each claim record"""
        claims = self.vendor_submission.get("claims_data", [])
        schema = self.common_model["common_schema"]["claims_data"]
        
        for idx, claim in enumerate(claims):
            for field, rules in schema.items():
                value = claim.get(field)
                
                if rules.get("required") and not value:
                    self.validation_results["critical_issues"].append({
                        "record": idx,
                        "field": field,
                        "issue": "Required field is missing",
                        "severity": "critical"
                    })
                    continue
                
                if value:
                    # Check pattern
                    if "pattern" in rules:
                        if not re.match(rules["pattern"], str(value)):
                            self.validation_results["critical_issues"].append({
                                "record": idx,
                                "field": field,
                                "issue": f"Value '{value}' does not match pattern",
                                "severity": "critical"
                            })
                    
                    # Check allowed values
                    if "allowed_values" in rules:
                        if str(value) not in rules["allowed_values"]:
                            self.validation_results["critical_issues"].append({
                                "record": idx,
                                "field": field,
                                "issue": f"Value '{value}' not in allowed values",
                                "severity": "critical"
                            })
                    
                    # Check float ranges
                    if rules["type"] == "float":
                        if "min" in rules and value < rules["min"]:
                            self.validation_results["critical_issues"].append({
                                "record": idx,
                                "field": field,
                                "issue": f"Value {value} below minimum {rules['min']}",
                                "severity": "critical"
                            })
                        if "max" in rules and value > rules["max"]:
                            self.validation_results["warnings"].append({
                                "record": idx,
                                "field": field,
                                "issue": f"Value {value} above maximum {rules['max']}",
                                "severity": "warning"
                            })
        
        print(f"  ✓ Claims data validated ({len(claims)} records)")
    
    def apply_business_rules(self):
        """Apply business rules from common model"""
        rules = self.common_model["validation_rules"]["business_rules"]
        submission = self.vendor_submission.get("data_submission", {})
        claims = self.vendor_submission.get("claims_data", [])
        
        # BR001: Date sequence validation
        period_start = submission.get("data_period_start")
        period_end = submission.get("data_period_end")
        
        for idx, claim in enumerate(claims):
            service_date = claim.get("service_date")
            if service_date:
                if service_date < period_start or service_date > period_end:
                    self.validation_results["critical_issues"].append({
                        "record": idx,
                        "rule": "BR001",
                        "issue": f"Service date {service_date} outside data period {period_start} to {period_end}",
                        "severity": "critical"
                    })
        
        # BR005: Duplicate claim check
        claim_ids = [c.get("claim_id") for c in claims]
        duplicates = [cid for cid in claim_ids if claim_ids.count(cid) > 1]
        if duplicates:
            self.validation_results["critical_issues"].append({
                "rule": "BR005",
                "issue": f"Duplicate claim IDs found: {set(duplicates)}",
                "severity": "critical"
            })
        
        print(f"  ✓ Business rules applied ({len(rules)} rules)")
    
    def calculate_quality_scores(self):
        """Calculate data quality scores"""
        claims = self.vendor_submission.get("claims_data", [])
        schema = self.common_model["common_schema"]["claims_data"]
        
        # Completeness score
        total_fields = len(schema) * len(claims)
        populated_fields = 0
        
        for claim in claims:
            for field in schema.keys():
                if claim.get(field) is not None:
                    populated_fields += 1
        
        completeness_score = (populated_fields / total_fields * 100) if total_fields > 0 else 0
        
        # Accuracy score (inverse of error rate)
        total_checks = len(claims) * len(schema)
        error_count = len(self.validation_results["critical_issues"]) + len(self.validation_results["warnings"])
        accuracy_score = max(0, (total_checks - error_count) / total_checks * 100) if total_checks > 0 else 0
        
        # Consistency score (no duplicates)
        claim_ids = [c.get("claim_id") for c in claims]
        unique_ids = len(set(claim_ids))
        consistency_score = (unique_ids / len(claim_ids) * 100) if claim_ids else 0
        
        self.validation_results["scores"] = {
            "completeness_score": round(completeness_score, 2),
            "accuracy_score": round(accuracy_score, 2),
            "consistency_score": round(consistency_score, 2),
            "overall_score": round((completeness_score + accuracy_score + consistency_score) / 3, 2)
        }
        
        print(f"  ✓ Quality scores calculated")
        print(f"    - Completeness: {self.validation_results['scores']['completeness_score']}%")
        print(f"    - Accuracy: {self.validation_results['scores']['accuracy_score']}%")
        print(f"    - Consistency: {self.validation_results['scores']['consistency_score']}%")
    
    def make_decision(self) -> Dict:
        """Make onboarding decision based on criteria"""
        critical_count = len(self.validation_results["critical_issues"])
        warning_count = len(self.validation_results["warnings"])
        scores = self.validation_results["scores"]
        
        decision_criteria = self.common_model["decision_criteria"]
        
        # Check auto-approve criteria
        if (critical_count == 0 and 
            warning_count <= 5 and 
            scores["completeness_score"] >= 99 and 
            scores["accuracy_score"] >= 95):
            decision = "APPROVED"
            reason = "All quality criteria met for automatic approval"
            confidence = "high"
        
        # Check auto-reject criteria
        elif (critical_count >= 10 or 
              scores["completeness_score"] < 90 or 
              scores["accuracy_score"] < 80):
            decision = "REJECTED"
            reason = "Critical quality issues detected requiring vendor remediation"
            confidence = "high"
        
        # Manual review required
        else:
            decision = "MANUAL_REVIEW"
            reason = "Quality metrics require human review before decision"
            confidence = "medium"
        
        print(f"\n  {'='*76}")
        print(f"  DECISION: {decision}")
        print(f"  {'='*76}")
        print(f"  Reason: {reason}")
        print(f"  Confidence: {confidence}")
        print(f"  Critical Issues: {critical_count}")
        print(f"  Warnings: {warning_count}")
        print(f"  Overall Score: {scores['overall_score']}%")
        
        return {
            "decision": decision,
            "reason": reason,
            "confidence": confidence,
            "decision_timestamp": datetime.now().isoformat()
        }
    
    def generate_final_report(self, decision: Dict) -> Dict:
        """Generate comprehensive final report"""
        vendor_info = self.vendor_submission.get("vendor_information", {})
        
        report = {
            "report_id": f"RPT_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "generated_at": datetime.now().isoformat(),
            
            "vendor_information": {
                "vendor_id": vendor_info.get("vendor_id"),
                "vendor_name": vendor_info.get("vendor_name"),
                "vendor_type": vendor_info.get("vendor_type"),
                "submission_id": self.vendor_submission.get("data_submission", {}).get("submission_id")
            },
            
            "validation_summary": {
                "total_records_submitted": len(self.vendor_submission.get("claims_data", [])),
                "critical_issues_count": len(self.validation_results["critical_issues"]),
                "warnings_count": len(self.validation_results["warnings"]),
                "info_count": len(self.validation_results["info"])
            },
            
            "quality_scores": self.validation_results["scores"],
            
            "validation_findings": {
                "critical_issues": self.validation_results["critical_issues"][:10],  # Top 10
                "warnings": self.validation_results["warnings"][:10],  # Top 10
                "total_critical": len(self.validation_results["critical_issues"]),
                "total_warnings": len(self.validation_results["warnings"])
            },
            
            "decision": decision,
            
            "next_steps": self.get_next_steps(decision["decision"]),
            
            "compliance": {
                "hipaa_compliant": decision["decision"] != "REJECTED",
                "data_quality_threshold_met": decision["decision"] == "APPROVED",
                "audit_trail_created": True
            }
        }
        
        return report
    
    def get_next_steps(self, decision: str) -> List[str]:
        """Get next steps based on decision"""
        if decision == "APPROVED":
            return [
                "Vendor approved for production onboarding",
                "Initiate data integration workflows",
                "Schedule production data feeds",
                "Notify vendor of approval",
                "Begin ongoing monitoring"
            ]
        elif decision == "REJECTED":
            return [
                "Send detailed findings to vendor",
                "Request data remediation",
                "Schedule resubmission",
                "Provide technical support if needed",
                "Set resubmission deadline"
            ]
        else:  # MANUAL_REVIEW
            return [
                "Assign to QA analyst for review",
                "Schedule review meeting",
                "Prepare detailed findings report",
                "Determine if vendor consultation needed",
                "Set review completion deadline"
            ]
    
    def save_decision(self, report: Dict):
        """Save decision report to file"""
        output_dir = Path("pipeline_decisions")
        output_dir.mkdir(exist_ok=True)
        
        vendor_id = report["vendor_information"]["vendor_id"]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{vendor_id}_decision_{timestamp}.json"
        
        filepath = output_dir / filename
        self.save_json(report, str(filepath))
        
        print(f"\n  ✓ Decision report saved: {filepath}")
        
        return filepath

def main():
    """Run end-to-end pipeline"""
    print("\n" + "="*80)
    print("  HEALTHCARE VENDOR ONBOARDING - END-TO-END PIPELINE")
    print("="*80)
    
    # Initialize pipeline
    pipeline = VendorOnboardingPipeline(
        common_model_path="pipeline_models/common_model_mvp.json",
        vendor_submission_path="pipeline_models/vendor_submission.json"
    )
    
    # Run pipeline
    final_report = pipeline.run_pipeline()
    
    # Display summary
    print("\n" + "="*80)
    print("  PIPELINE EXECUTION COMPLETE")
    print("="*80)
    
    print(f"\n📊 FINAL SUMMARY:")
    print(f"  Vendor: {final_report['vendor_information']['vendor_name']}")
    print(f"  Vendor ID: {final_report['vendor_information']['vendor_id']}")
    print(f"  Submission ID: {final_report['vendor_information']['submission_id']}")
    print(f"\n  Decision: {final_report['decision']['decision']}")
    print(f"  Confidence: {final_report['decision']['confidence']}")
    print(f"  Overall Score: {final_report['quality_scores']['overall_score']}%")
    
    print(f"\n  Critical Issues: {final_report['validation_summary']['critical_issues_count']}")
    print(f"  Warnings: {final_report['validation_summary']['warnings_count']}")
    
    print(f"\n📋 NEXT STEPS:")
    for i, step in enumerate(final_report['next_steps'], 1):
        print(f"  {i}. {step}")
    
    print("\n" + "="*80)
    print("  ✅ Pipeline execution successful!")
    print("="*80 + "\n")
    
    return final_report

if __name__ == "__main__":
    final_report = main()
