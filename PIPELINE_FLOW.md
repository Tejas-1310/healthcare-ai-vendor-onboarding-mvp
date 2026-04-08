# 🔄 End-to-End Pipeline Flow Diagram

## Complete Vendor Onboarding Pipeline

```
┌─────────────────────────────────────────────────────────────────────┐
│                    VENDOR SUBMISSION INPUT                          │
│                                                                     │
│  📄 vendor_submission.json                                         │
│  ├── Vendor Information (ID, Name, Type, Contact)                 │
│  ├── Data Submission (Dates, Record Count, Format)                │
│  ├── Claims Data (Array of claim records)                         │
│  ├── Metadata (File size, checksum, encryption)                   │
│  └── Vendor Attestation (Compliance confirmations)                │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                    COMMON MODEL MVP (STANDARD)                      │
│                                                                     │
│  📋 common_model_mvp.json                                          │
│  ├── Common Schema (Field definitions, patterns, types)           │
│  ├── Validation Rules (BR001-BR005)                               │
│  ├── Quality Thresholds (Completeness, Accuracy, Consistency)     │
│  ├── Decision Criteria (Approve/Reject/Review conditions)         │
│  └── Compliance Requirements (HIPAA, retention, audit)            │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                  PIPELINE EXECUTION (6 STEPS)                       │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
        ┌─────────────────────────────────────────────┐
        │  STEP 1: Validate Vendor Information        │
        │  ✓ Check vendor ID format (VND######)       │
        │  ✓ Validate vendor name                     │
        │  ✓ Verify vendor type                       │
        │  ✓ Check contact email pattern              │
        │  ✓ Validate phone number format             │
        └─────────────────────────────────────────────┘
                              ↓
        ┌─────────────────────────────────────────────┐
        │  STEP 2: Validate Submission Metadata       │
        │  ✓ Check submission ID format               │
        │  ✓ Validate date ranges                     │
        │  ✓ Verify record count (1-1,000,000)        │
        │  ✓ Check file format                        │
        │  ✓ Validate data period                     │
        └─────────────────────────────────────────────┘
                              ↓
        ┌─────────────────────────────────────────────┐
        │  STEP 3: Validate Claims Data               │
        │  ✓ Check member ID pattern (M######)        │
        │  ✓ Validate claim ID format (CLM###)        │
        │  ✓ Verify NPI (10 digits)                   │
        │  ✓ Check ICD-10 diagnosis codes             │
        │  ✓ Validate CPT procedure codes             │
        │  ✓ Check service dates                      │
        │  ✓ Validate claim amounts (0-100K)          │
        │  ✓ Verify place of service codes            │
        │  ✓ Check claim status values                │
        └─────────────────────────────────────────────┘
                              ↓
        ┌─────────────────────────────────────────────┐
        │  STEP 4: Apply Business Rules               │
        │  ✓ BR001: Date sequence validation          │
        │  ✓ BR002: Claim amount validation           │
        │  ✓ BR003: Member ID format check            │
        │  ✓ BR004: NPI validation                    │
        │  ✓ BR005: Duplicate claim detection         │
        └─────────────────────────────────────────────┘
                              ↓
        ┌─────────────────────────────────────────────┐
        │  STEP 5: Calculate Quality Scores           │
        │  📊 Completeness Score (0-100%)             │
        │  📊 Accuracy Score (0-100%)                 │
        │  📊 Consistency Score (0-100%)              │
        │  📊 Overall Score (average of 3)            │
        └─────────────────────────────────────────────┘
                              ↓
        ┌─────────────────────────────────────────────┐
        │  STEP 6: Make Decision                      │
        │                                             │
        │  IF: Critical=0 AND Warnings≤5 AND          │
        │      Completeness≥99% AND Accuracy≥95%      │
        │  ➜  DECISION: APPROVED ✅                   │
        │                                             │
        │  ELSE IF: Critical≥10 OR Completeness<90%   │
        │           OR Accuracy<80%                   │
        │  ➜  DECISION: REJECTED ❌                   │
        │                                             │
        │  ELSE:                                      │
        │  ➜  DECISION: MANUAL_REVIEW ⚠️             │
        └─────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                    DECISION OUTPUT                                  │
│                                                                     │
│  📄 VND000123_decision_20260408_090350.json                        │
│                                                                     │
│  ├── Report ID & Timestamp                                         │
│  ├── Vendor Information                                            │
│  ├── Validation Summary (Critical, Warnings, Info counts)          │
│  ├── Quality Scores (Completeness, Accuracy, Consistency)          │
│  ├── Validation Findings (Top 10 issues)                           │
│  ├── Decision (APPROVED/REJECTED/MANUAL_REVIEW)                    │
│  ├── Next Steps (5 action items)                                   │
│  └── Compliance (HIPAA, Quality thresholds, Audit trail)           │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│                    NEXT STEPS (Based on Decision)                   │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
    ┌───────────────┬─────────────────┬──────────────────┐
    │               │                 │                  │
    ↓               ↓                 ↓                  ↓
┌─────────┐  ┌──────────┐  ┌────────────────┐  ┌──────────────┐
│APPROVED │  │REJECTED  │  │MANUAL_REVIEW   │  │COMPLIANCE    │
│✅       │  │❌        │  │⚠️              │  │🔒           │
└─────────┘  └──────────┘  └────────────────┘  └──────────────┘
    │             │               │                    │
    ↓             ↓               ↓                    ↓
┌─────────┐  ┌──────────┐  ┌────────────────┐  ┌──────────────┐
│• Notify │  │• Send    │  │• Assign to     │  │• HIPAA       │
│  vendor │  │  findings│  │  QA analyst    │  │  compliant   │
│• Start  │  │• Request │  │• Schedule      │  │• Audit trail │
│  data   │  │  fix     │  │  review        │  │  created     │
│  feeds  │  │• Set     │  │• Prepare       │  │• Encrypted   │
│• Begin  │  │  deadline│  │  report        │  │  storage     │
│  monitor│  │• Track   │  │• Consult       │  │• Access      │
│         │  │  progress│  │  vendor        │  │  controlled  │
└─────────┘  └──────────┘  └────────────────┘  └──────────────┘
```

---

## Decision Flow Detail

```
┌─────────────────────────────────────────────────────────────┐
│              DECISION CRITERIA EVALUATION                   │
└─────────────────────────────────────────────────────────────┘
                          ↓
        ┌─────────────────────────────────────┐
        │  Count Critical Issues              │
        │  Count Warnings                     │
        │  Calculate Completeness Score       │
        │  Calculate Accuracy Score           │
        │  Calculate Consistency Score        │
        └─────────────────────────────────────┘
                          ↓
        ┌─────────────────────────────────────┐
        │  Check Auto-Approve Criteria        │
        │  ✓ Critical = 0?                    │
        │  ✓ Warnings ≤ 5?                    │
        │  ✓ Completeness ≥ 99%?              │
        │  ✓ Accuracy ≥ 95%?                  │
        └─────────────────────────────────────┘
                          ↓
                    YES ↙   ↘ NO
                       ↓     ↓
            ┌──────────┐   ┌─────────────────────────┐
            │APPROVED  │   │ Check Auto-Reject       │
            │✅        │   │ ✓ Critical ≥ 10?        │
            │          │   │ ✓ Completeness < 90%?   │
            │Confidence│   │ ✓ Accuracy < 80%?       │
            │  HIGH    │   │ ✓ Duplicates > 5%?      │
            └──────────┘   └─────────────────────────┘
                                    ↓
                              YES ↙   ↘ NO
                                 ↓     ↓
                      ┌──────────┐   ┌──────────────┐
                      │REJECTED  │   │MANUAL_REVIEW │
                      │❌        │   │⚠️            │
                      │          │   │              │
                      │Confidence│   │Confidence    │
                      │  HIGH    │   │  MEDIUM      │
                      └──────────┘   └──────────────┘
```

---

## Data Flow

```
INPUT                  VALIDATION              SCORING              DECISION
─────                  ──────────              ───────              ────────

Vendor                 Schema Check            Completeness         Auto-Approve
Submission      ──►    Pattern Match    ──►    Accuracy      ──►    Auto-Reject
JSON                   Business Rules          Consistency          Manual Review
                       Range Check             Overall Score
                       Duplicate Check
```

---

## Quality Score Calculation

```
┌─────────────────────────────────────────────────────────────┐
│                  QUALITY SCORE FORMULAS                     │
└─────────────────────────────────────────────────────────────┘

Completeness Score:
  = (Populated Fields / Total Required Fields) × 100
  = (45 / 45) × 100 = 100%

Accuracy Score:
  = ((Total Checks - Errors) / Total Checks) × 100
  = ((45 - 0) / 45) × 100 = 100%

Consistency Score:
  = (Unique IDs / Total IDs) × 100
  = (5 / 5) × 100 = 100%

Overall Score:
  = (Completeness + Accuracy + Consistency) / 3
  = (100 + 100 + 100) / 3 = 100%
```

---

## Validation Severity Levels

```
┌─────────────┬──────────────────────────────────────────────┐
│  SEVERITY   │  DESCRIPTION                                 │
├─────────────┼──────────────────────────────────────────────┤
│  🔴 CRITICAL│  Must be fixed before approval               │
│             │  Examples: Missing required fields,          │
│             │            Invalid formats, Business rule    │
│             │            violations, Duplicates            │
├─────────────┼──────────────────────────────────────────────┤
│  🟡 WARNING │  Should be reviewed but not blocking         │
│             │  Examples: Values near thresholds,           │
│             │            Minor format issues,              │
│             │            Optional field issues             │
├─────────────┼──────────────────────────────────────────────┤
│  ℹ️  INFO    │  Informational only, no action needed       │
│             │  Examples: Data statistics, Metadata,        │
│             │            Processing notes                  │
└─────────────┴──────────────────────────────────────────────┘
```

---

## Pipeline Execution Time

```
┌────────────────────────────────────────────────────────┐
│  STEP                          TIME                    │
├────────────────────────────────────────────────────────┤
│  1. Validate Vendor Info       < 0.1 seconds           │
│  2. Validate Metadata          < 0.1 seconds           │
│  3. Validate Claims Data       < 0.5 seconds (5 recs)  │
│  4. Apply Business Rules       < 0.2 seconds           │
│  5. Calculate Scores           < 0.1 seconds           │
│  6. Make Decision              < 0.1 seconds           │
├────────────────────────────────────────────────────────┤
│  TOTAL EXECUTION TIME          ~ 1.1 seconds           │
└────────────────────────────────────────────────────────┘

Scales linearly with record count:
  - 5 records: ~1 second
  - 100 records: ~5 seconds
  - 1000 records: ~30 seconds
```

---

## Error Handling Flow

```
┌─────────────────────────────────────────────────────────┐
│  ERROR OCCURS DURING VALIDATION                         │
└─────────────────────────────────────────────────────────┘
                    ↓
        ┌───────────────────────────┐
        │  Classify Error Severity  │
        │  • Critical               │
        │  • Warning                │
        │  • Info                   │
        └───────────────────────────┘
                    ↓
        ┌───────────────────────────┐
        │  Add to Results           │
        │  • Record number          │
        │  • Field name             │
        │  • Error message          │
        │  • Severity level         │
        └───────────────────────────┘
                    ↓
        ┌───────────────────────────┐
        │  Continue Validation      │
        │  (Don't stop on error)    │
        └───────────────────────────┘
                    ↓
        ┌───────────────────────────┐
        │  Aggregate All Errors     │
        │  • Group by severity      │
        │  • Count occurrences      │
        │  • Generate summary       │
        └───────────────────────────┘
                    ↓
        ┌───────────────────────────┐
        │  Include in Decision      │
        │  Report                   │
        └───────────────────────────┘
```

---

## Integration Points

```
┌─────────────────────────────────────────────────────────────┐
│              SYSTEM INTEGRATION OPTIONS                     │
└─────────────────────────────────────────────────────────────┘

1. REST API
   POST /api/v1/onboard-vendor
   ├── Input: vendor_submission.json
   └── Output: decision_report.json

2. Kafka Event Stream
   Topic: vendor-submissions
   ├── Consume: Vendor data
   ├── Process: Run pipeline
   └── Produce: Decision to vendor-decisions topic

3. Batch Processing
   Cron Job: Daily at 2 AM
   ├── Scan: New submissions folder
   ├── Process: Each submission
   └── Output: Decision reports

4. S3 Trigger
   S3 Event: New file uploaded
   ├── Lambda: Triggered
   ├── Process: Run pipeline
   └── Output: Save to S3 decisions bucket
```

---

*Complete end-to-end pipeline with automated decision making* 🚀
