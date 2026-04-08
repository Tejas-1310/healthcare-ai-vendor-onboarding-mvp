"""
Demo Runner Script for Leadership Presentation
Automatically sets up and runs the complete demo flow
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://127.0.0.1:8000"

def print_header(text):
    print("\n" + "="*80)
    print(f"  {text}")
    print("="*80 + "\n")

def print_step(step_num, text):
    print(f"\n{'='*80}")
    print(f"STEP {step_num}: {text}")
    print(f"{'='*80}\n")

def print_success(text):
    print(f"✓ {text}")

def print_info(text):
    print(f"ℹ {text}")

def print_json(data, indent=2):
    print(json.dumps(data, indent=indent))

def check_api_health():
    """Check if API is running"""
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print_success("API is running")
            return True
        else:
            print(f"✗ API returned status code: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to API. Please start the server:")
        print("  uvicorn app.main:app --reload")
        return False

def seed_demo_data():
    """Seed demo data"""
    print_step(1, "Seeding Demo Data")
    print_info("Creating vendor contract and processing sample batches...")
    
    response = requests.post(f"{BASE_URL}/seed/demo")
    
    if response.status_code == 200:
        data = response.json()
        print_success("Demo data seeded successfully")
        print_json(data)
        return data
    else:
        print(f"✗ Failed to seed data: {response.text}")
        return None

def list_contracts():
    """List all vendor contracts"""
    print_step(2, "Viewing Registered Vendor Contracts")
    
    response = requests.get(f"{BASE_URL}/contracts")
    
    if response.status_code == 200:
        contracts = response.json()
        print_success(f"Found {len(contracts)} vendor contract(s)")
        for contract in contracts:
            print(f"\n  Vendor: {contract['vendor_name']}")
            print(f"  Vendor ID: {contract['vendor_id']}")
            print(f"  Feed Type: {contract['feed_type']}")
            print(f"  Version: {contract['version']}")
        return contracts
    else:
        print(f"✗ Failed to list contracts: {response.text}")
        return []

def get_contract_details(vendor_id, feed_type):
    """Get detailed contract information"""
    print_step(3, f"Viewing Contract Details: {vendor_id} - {feed_type}")
    
    response = requests.get(f"{BASE_URL}/contracts/{vendor_id}/{feed_type}")
    
    if response.status_code == 200:
        contract = response.json()
        print_success("Contract retrieved")
        print(f"\n  Fields defined: {len(contract['fields'])}")
        print(f"  Business rules: {len(contract['business_rules'])}")
        print(f"  Primary keys: {', '.join(contract['primary_keys'])}")
        
        print("\n  Sample Field Definitions:")
        for field in contract['fields'][:3]:
            print(f"    - {field['name']}: {field['field_type']} (required: {field['required']})")
        
        print("\n  Sample Business Rules:")
        for rule in contract['business_rules']:
            print(f"    - {rule['rule_id']}: {rule['description']}")
        
        return contract
    else:
        print(f"✗ Failed to get contract: {response.text}")
        return None

def list_reports():
    """List all QA reports"""
    print_step(4, "Viewing QA Reports")
    
    response = requests.get(f"{BASE_URL}/reports")
    
    if response.status_code == 200:
        reports = response.json()
        print_success(f"Found {len(reports)} QA report(s)")
        
        print("\n  Report Summary:")
        print(f"  {'Batch ID':<25} {'Status':<15} {'Critical':<10} {'Warnings':<10}")
        print(f"  {'-'*70}")
        
        for report in reports:
            status_icon = "✓" if report['status'] == 'approved' else "✗"
            print(f"  {status_icon} {report['batch_id']:<23} {report['status']:<15} {report['critical_count']:<10} {report['warning_count']:<10}")
        
        return reports
    else:
        print(f"✗ Failed to list reports: {response.text}")
        return []

def get_report_details(batch_id, report_type="clean"):
    """Get detailed report for a batch"""
    step_num = 5 if report_type == "clean" else 6
    title = "Clean Batch (APPROVED)" if report_type == "clean" else "Problem Batch (REJECTED)"
    
    print_step(step_num, f"Analyzing {title}")
    print_info(f"Batch ID: {batch_id}")
    
    response = requests.get(f"{BASE_URL}/reports/{batch_id}")
    
    if response.status_code == 200:
        report = response.json()
        
        print(f"\n  📊 BATCH PROFILE")
        print(f"  {'─'*70}")
        print(f"  Records: {report['batch_profile']['row_count']}")
        print(f"  Fields: {report['batch_profile']['column_count']}")
        print(f"  Status: {report['status'].upper()}")
        
        print(f"\n  🔍 FINDINGS SUMMARY")
        print(f"  {'─'*70}")
        print(f"  Critical Issues: {report['critical_count']}")
        print(f"  Warnings: {report['warning_count']}")
        print(f"  Info: {report['info_count']}")
        
        if report['validation_findings']:
            print(f"\n  ⚠️  VALIDATION FINDINGS")
            print(f"  {'─'*70}")
            for i, finding in enumerate(report['validation_findings'][:5], 1):
                severity_icon = "🔴" if finding['severity'] == 'critical' else "🟡" if finding['severity'] == 'warning' else "ℹ️"
                print(f"  {severity_icon} {finding['message']}")
            
            if len(report['validation_findings']) > 5:
                print(f"  ... and {len(report['validation_findings']) - 5} more findings")
        
        if report['anomaly_findings']:
            print(f"\n  📈 ANOMALY DETECTION")
            print(f"  {'─'*70}")
            for finding in report['anomaly_findings']:
                print(f"  • {finding['message']}")
        
        print(f"\n  📝 EXECUTIVE SUMMARY")
        print(f"  {'─'*70}")
        summary_lines = report['summary'].split('\n')
        for line in summary_lines:
            if line.strip():
                print(f"  {line.strip()}")
        
        print(f"\n  💡 RECOMMENDATION")
        print(f"  {'─'*70}")
        if report['status'] == 'approved':
            print(f"  ✓ APPROVE for production onboarding")
            print(f"  ✓ All quality checks passed")
            print(f"  ✓ Ready for downstream processing")
        elif report['status'] == 'rejected':
            print(f"  ✗ REJECT - Send back to vendor for remediation")
            print(f"  ✗ Critical issues must be resolved")
            print(f"  ✗ Provide detailed findings to vendor")
        else:
            print(f"  ⚠ REVIEW REQUIRED - Manual QA analyst review recommended")
        
        return report
    else:
        print(f"✗ Failed to get report: {response.text}")
        return None

def show_runtime_config():
    """Show runtime configuration"""
    print_step(7, "System Configuration")
    
    response = requests.get(f"{BASE_URL}/runtime")
    
    if response.status_code == 200:
        config = response.json()
        print_success("Runtime configuration")
        print(f"\n  Kafka Enabled: {config['kafka_enabled']}")
        print(f"  Storage Path: {config['storage_path']}")
        print(f"  Contracts Path: {config['contracts_path']}")
        print(f"  Reports Path: {config['reports_path']}")
        
        if config['kafka_enabled']:
            print(f"\n  Kafka Configuration:")
            print(f"    Bootstrap Servers: {config['kafka_bootstrap_servers']}")
            print(f"    Request Topic: {config['kafka_request_topic']}")
            print(f"    Report Topic: {config['kafka_report_topic']}")
        
        return config
    else:
        print(f"✗ Failed to get runtime config: {response.text}")
        return None

def main():
    """Run complete demo flow"""
    print_header("🏥 Healthcare AI Vendor Onboarding - Leadership Demo")
    print("This demo showcases automated data quality validation for healthcare vendor data")
    print(f"Demo started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check API health
    if not check_api_health():
        return
    
    time.sleep(1)
    
    # Seed demo data
    seed_result = seed_demo_data()
    if not seed_result:
        return
    
    time.sleep(1)
    
    # List contracts
    contracts = list_contracts()
    if not contracts:
        return
    
    time.sleep(1)
    
    # Get contract details
    if contracts:
        contract = get_contract_details(contracts[0]['vendor_id'], contracts[0]['feed_type'])
    
    time.sleep(1)
    
    # List reports
    reports = list_reports()
    if not reports:
        return
    
    time.sleep(1)
    
    # Analyze clean batch
    clean_batch = next((r for r in reports if 'clean' in r['batch_id']), None)
    if clean_batch:
        get_report_details(clean_batch['batch_id'], "clean")
    
    time.sleep(1)
    
    # Analyze problem batch
    bad_batch = next((r for r in reports if 'bad' in r['batch_id']), None)
    if bad_batch:
        get_report_details(bad_batch['batch_id'], "problem")
    
    time.sleep(1)
    
    # Show runtime config
    show_runtime_config()
    
    # Final summary
    print_header("✅ Demo Complete")
    print("Key Takeaways:")
    print("  1. Automated validation catches issues in seconds vs hours of manual review")
    print("  2. Clear, actionable findings for vendor remediation")
    print("  3. Explainable AI with rule-based + ML anomaly detection")
    print("  4. Production-ready architecture with API and event-driven options")
    print("\nNext Steps:")
    print("  • Review detailed reports at: http://127.0.0.1:8000/docs")
    print("  • Explore API documentation")
    print("  • Discuss pilot implementation")
    print(f"\nDemo completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n" + "="*80 + "\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user")
    except Exception as e:
        print(f"\n\n✗ Demo failed with error: {e}")
        import traceback
        traceback.print_exc()
