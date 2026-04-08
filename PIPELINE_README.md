# 🔄 End-to-End Vendor Onboarding Pipeline

## Overview

Complete automated pipeline for healthcare vendor onboarding with AI-powered decision making. The pipeline validates vendor submissions against a common data model and automatically makes APPROVE/REJECT/REVIEW decisions.

---

## 📁 Pipeline Components

### 1. Common Model MVP (`pipeline_models/common_model_mvp.json`)
**Purpose:** Standard data model that all vendors must conform to

**Contains:**
- **Common Schema:** Field definitions, data types, patterns, validation rules
- **Validation Rules:** Business rules (BR001-BR005) with severity levels
- **Data Quality Thresholds:** Completeness, accuracy, consistency, timeliness
- **Decision Criteria:** Auto-approve, auto-reject, manual review conditions
- **Compliance Requirements:** HIPAA, data retention, audit logging

**Key Sections:**
```json
{
  "common_schema": {
    "vendor_information": {...},
    "data_submission": {...},
    "claims_data": {...}
  },
  "validation_rules": {
    "business_rules": [...],
    "data_quality_thresholds": {...}
  },
  "decision_criteria": {
    "auto_approve": {...},
    "auto_reject": {...},
    "manual_review": {...}
  }
}
```

---

### 2. Vendor Submission (`pipeline_models/vendor_submission.json`)
**Purpose:** Actual data submitted by vendor for onboarding

**Contains:**
- **Vendor Information:** ID, name, type, contact details
- **Data Submission:** Submission metadata, date ranges, record counts
- **Claims Data:** Array of claim records with all required fields
- **Metadata:** File size, checksum, encryption details
- **Vendor Attestation:** Compliance confirmations, attested by, date

**Example Structure:**
```json
{
  "vendor_information": {
    "vendor_id": "VND000123",
    "vendor_name": "HealthCare Solutions Inc.",
    "vendor_type": "claims_processor"
  },
  "claims_data": [
    {
      "member_id": "M123456",
      "claim_id": "CLM001",
      "provider_npi": "1234567890",
      "diagnosis_code": "E11.9",
      "claim_amount": 250.00
    }
  ]
}
```

---

### 3. Pipeline Script (`end_to_end_pipeline.py`)
**Purpose:** Executes complete validation and decision-making workflow

**Pipeline Steps:**
1. **Validate Vendor Information** - Check vendor ID, name, type, contact
2. **Validate Submission Metadata** - Check dates, record counts, format
3. **Validate Claims Data** - Field-by-field validation against schema
4. **Apply Business Rules** - Execute BR001-BR005 rules
5. **Calculate Quality Scores** - Completeness, accuracy, consistency
6. **Make Decision** - APPROVE/REJECT/MANUAL_REVIEW based on criteria

---

## 🚀 How to Run the Pipeline

### Quick Start:
```bash
cd C:\Users\tejas\CascadeProjects\healthcare_ai_vendor_onboarding_mvp
.venv\Scripts\activate
python end_to_end_pipeline.py
```

### Expected Output:
```
================================================================================
  HEALTHCARE VENDOR ONBOARDING - END-TO-END PIPELINE
================================================================================

[STEP 1/6] Validating Vendor Information...
  ✓ Vendor information validated
[STEP 2/6] Validating Data Submission Metadata...
  ✓ Submission metadata validated
[STEP 3/6] Validating Claims Data...
  ✓ Claims data validated (5 records)
[STEP 4/6] Applying Business Rules...
  ✓ Business rules applied (5 rules)
[STEP 5/6] Calculating Quality Scores...
  ✓ Quality scores calculated
    - Completeness: 100.0%
    - Accuracy: 100.0%
    - Consistency: 100.0%
[STEP 6/6] Making Onboarding Decision...

  ============================================================================
  DECISION: APPROVED
  ============================================================================
  Reason: All quality criteria met for automatic approval
  Confidence: high
  Critical Issues: 0
  Warnings: 0
  Overall Score: 100.0%
```

---

## 📊 Decision Logic

### Auto-APPROVE Criteria:
✅ Critical issues count == 0
✅ Warning issues count <= 5
✅ Completeness score >= 99%
✅ Accuracy score >= 95%

**Result:** Vendor approved for production onboarding

---

### Auto-REJECT Criteria:
❌ Critical issues count >= 10
❌ Completeness score < 90%
❌ Accuracy score < 80%
❌ Duplicate percentage > 5%

**Result:** Send back to vendor for remediation

---

### MANUAL_REVIEW Criteria:
⚠️ Critical issues count between 1-9
⚠️ Warning issues count > 5
⚠️ Anomaly detected
⚠️ New vendor (first submission)

**Result:** Assign to QA analyst for human review

---

## 📄 Decision Output

### Output Location:
```
pipeline_decisions/VND000123_decision_20260408_090350.json
```

### Decision Report Structure:
```json
{
  "report_id": "RPT_20260408090350",
  "generated_at": "2026-04-08T09:03:50",
  
  "vendor_information": {
    "vendor_id": "VND000123",
    "vendor_name": "HealthCare Solutions Inc.",
    "vendor_type": "claims_processor",
    "submission_id": "SUB20260408"
  },
  
  "validation_summary": {
    "total_records_submitted": 5,
    "critical_issues_count": 0,
    "warnings_count": 0,
    "info_count": 0
  },
  
  "quality_scores": {
    "completeness_score": 100.0,
    "accuracy_score": 100.0,
    "consistency_score": 100.0,
    "overall_score": 100.0
  },
  
  "validation_findings": {
    "critical_issues": [],
    "warnings": [],
    "total_critical": 0,
    "total_warnings": 0
  },
  
  "decision": {
    "decision": "APPROVED",
    "reason": "All quality criteria met for automatic approval",
    "confidence": "high",
    "decision_timestamp": "2026-04-08T09:03:50"
  },
  
  "next_steps": [
    "Vendor approved for production onboarding",
    "Initiate data integration workflows",
    "Schedule production data feeds",
    "Notify vendor of approval",
    "Begin ongoing monitoring"
  ],
  
  "compliance": {
    "hipaa_compliant": true,
    "data_quality_threshold_met": true,
    "audit_trail_created": true
  }
}
```

---

## 🔍 Validation Rules

### Business Rules (BR001-BR005):

**BR001: Date Sequence Validation**
- Service date must be within data period
- Severity: Critical

**BR002: Claim Amount Validation**
- Claim amount must be positive and within limits (0 < amount <= 100000)
- Severity: Critical

**BR003: Member ID Format**
- Member ID must follow pattern: ^M[0-9]{6}$
- Severity: Critical

**BR004: NPI Validation**
- Provider NPI must be exactly 10 digits
- Severity: Critical

**BR005: Duplicate Claim Check**
- No duplicate claim IDs allowed
- Severity: Critical

---

## 📈 Quality Scores

### Completeness Score:
- Measures percentage of required fields populated
- Formula: (populated_fields / total_fields) * 100
- Threshold: >= 99% for auto-approve

### Accuracy Score:
- Measures percentage of valid values
- Formula: ((total_checks - errors) / total_checks) * 100
- Threshold: >= 95% for auto-approve

### Consistency Score:
- Measures data consistency (no duplicates)
- Formula: (unique_ids / total_ids) * 100
- Threshold: >= 99% for auto-approve

### Overall Score:
- Average of all three scores
- Used for final decision making

---

## 🎯 Use Cases

### 1. New Vendor Onboarding
```python
# Submit new vendor data
pipeline = VendorOnboardingPipeline(
    common_model_path="pipeline_models/common_model_mvp.json",
    vendor_submission_path="pipeline_models/new_vendor_submission.json"
)
result = pipeline.run_pipeline()
```

### 2. Existing Vendor Re-validation
```python
# Re-validate existing vendor with new data
pipeline = VendorOnboardingPipeline(
    common_model_path="pipeline_models/common_model_mvp.json",
    vendor_submission_path="pipeline_models/vendor_resubmission.json"
)
result = pipeline.run_pipeline()
```

### 3. Batch Processing Multiple Vendors
```python
# Process multiple vendors
vendors = ["vendor1.json", "vendor2.json", "vendor3.json"]
for vendor_file in vendors:
    pipeline = VendorOnboardingPipeline(
        common_model_path="pipeline_models/common_model_mvp.json",
        vendor_submission_path=f"pipeline_models/{vendor_file}"
    )
    result = pipeline.run_pipeline()
```

---

## 🔧 Customization

### Add New Validation Rules:
Edit `pipeline_models/common_model_mvp.json`:
```json
{
  "validation_rules": {
    "business_rules": [
      {
        "rule_id": "BR006",
        "name": "Your New Rule",
        "description": "Rule description",
        "condition": "your_condition",
        "severity": "critical"
      }
    ]
  }
}
```

### Modify Decision Criteria:
Edit decision thresholds in `common_model_mvp.json`:
```json
{
  "decision_criteria": {
    "auto_approve": {
      "conditions": [
        "critical_issues_count == 0",
        "completeness_score >= 95"  // Changed from 99
      ]
    }
  }
}
```

### Add New Data Fields:
Add to schema in `common_model_mvp.json`:
```json
{
  "common_schema": {
    "claims_data": {
      "new_field": {
        "type": "string",
        "required": true,
        "pattern": "^[A-Z]{3}$"
      }
    }
  }
}
```

---

## 📊 Integration with Existing System

### API Integration:
```python
from fastapi import FastAPI
from end_to_end_pipeline import VendorOnboardingPipeline

app = FastAPI()

@app.post("/onboard-vendor")
async def onboard_vendor(vendor_data: dict):
    # Save vendor submission
    with open("temp_submission.json", "w") as f:
        json.dump(vendor_data, f)
    
    # Run pipeline
    pipeline = VendorOnboardingPipeline(
        common_model_path="pipeline_models/common_model_mvp.json",
        vendor_submission_path="temp_submission.json"
    )
    result = pipeline.run_pipeline()
    
    return result
```

### Kafka Integration:
```python
from kafka import KafkaConsumer
from end_to_end_pipeline import VendorOnboardingPipeline

consumer = KafkaConsumer('vendor-submissions')

for message in consumer:
    vendor_data = json.loads(message.value)
    
    # Run pipeline
    pipeline = VendorOnboardingPipeline(
        common_model_path="pipeline_models/common_model_mvp.json",
        vendor_submission_path=vendor_data
    )
    result = pipeline.run_pipeline()
    
    # Publish decision
    producer.send('vendor-decisions', result)
```

---

## 🎯 Next Steps After Decision

### If APPROVED:
1. ✅ Notify vendor of approval
2. ✅ Initiate data integration workflows
3. ✅ Schedule production data feeds
4. ✅ Begin ongoing monitoring
5. ✅ Add to approved vendors list

### If REJECTED:
1. ❌ Send detailed findings to vendor
2. ❌ Request data remediation
3. ❌ Provide technical support
4. ❌ Set resubmission deadline
5. ❌ Track remediation progress

### If MANUAL_REVIEW:
1. ⚠️ Assign to QA analyst
2. ⚠️ Schedule review meeting
3. ⚠️ Prepare detailed findings
4. ⚠️ Consult with vendor if needed
5. ⚠️ Make final decision within SLA

---

## 📁 File Structure

```
healthcare_ai_vendor_onboarding_mvp/
├── pipeline_models/
│   ├── common_model_mvp.json          # Standard data model
│   └── vendor_submission.json         # Vendor data submission
├── pipeline_decisions/
│   └── VND000123_decision_*.json      # Decision outputs
├── end_to_end_pipeline.py             # Main pipeline script
└── PIPELINE_README.md                 # This file
```

---

## 🔒 Compliance & Security

### HIPAA Compliance:
- ✅ PHI fields identified (member_id, provider_npi)
- ✅ Encryption required (AES-256)
- ✅ Audit logging enabled
- ✅ Access controls enforced

### Data Retention:
- ✅ 7-year retention period
- ✅ Archive after 90 days
- ✅ Secure deletion procedures

### Audit Trail:
- ✅ Every decision logged
- ✅ Timestamp recorded
- ✅ User actions tracked
- ✅ Version control maintained

---

## 📊 Metrics & Monitoring

### Track These KPIs:
- **Approval Rate:** % of vendors auto-approved
- **Rejection Rate:** % of vendors auto-rejected
- **Manual Review Rate:** % requiring human review
- **Average Processing Time:** Time from submission to decision
- **Quality Score Trends:** Track scores over time
- **Common Issues:** Most frequent validation failures

### Sample Metrics Dashboard:
```
Total Submissions: 100
├── Auto-Approved: 75 (75%)
├── Auto-Rejected: 15 (15%)
└── Manual Review: 10 (10%)

Average Quality Score: 94.5%
Average Processing Time: 2.3 seconds
Most Common Issue: Missing NPI (12 occurrences)
```

---

## ✅ Success Criteria

**Pipeline is successful when:**
- ✅ All validation steps complete without errors
- ✅ Decision is made (APPROVE/REJECT/REVIEW)
- ✅ Decision report is generated and saved
- ✅ Next steps are clearly defined
- ✅ Compliance requirements are met
- ✅ Audit trail is created

---

## 🚀 You're Ready!

**The end-to-end pipeline is complete and includes:**
1. ✅ Common data model (MVP JSON)
2. ✅ Vendor submission template
3. ✅ Complete validation pipeline
4. ✅ Automated decision making
5. ✅ Decision output with next steps
6. ✅ Full documentation

**Run it now:**
```bash
python end_to_end_pipeline.py
```

**Check the decision:**
```bash
cat pipeline_decisions/VND000123_decision_*.json
```

---

*Pipeline ready for production use | All systems operational* 🎉
