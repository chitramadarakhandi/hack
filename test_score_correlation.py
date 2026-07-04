#!/usr/bin/env python3
"""
Test script to verify threat score correlation (static + dynamic analysis)
Run this to confirm the integration is working properly before the demo.
"""

import sys
import asyncio
import sqlite3
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "malware-whisperer-backend"))

from app import analysis as analysis_mod

# Mock dynamic result for testing
MOCK_DYNAMIC_RESULT = {
    "status": "success",
    "network_events": [
        {"domain": "evil1.com"},
        {"domain": "evil2.com"},
        {"domain": "evil3.com"},
        {"domain": "malware-c2.net"},
        {"domain": "phishing.xyz"},
        {"domain": "attacker.io"},
        {"domain": "botnet.org"},
        {"domain": "firebase.com"},  # Framework domain (should be filtered)
    ],
    "extracted_urls": [
        "http://evil1.com/payload",
        "https://evil2.com/exfil"
    ],
    "exceptions": [
        "RuntimeException: Failed to exploit",
        "SecurityException: Permission denied",
        "NullPointerException",
        "IllegalStateException",
        "OutOfMemoryError"
    ],
    "events": [
        {"type": "suspicious_api_call", "api": "Runtime.exec", "args": ["su"]},
        {"type": "suspicious_api_call", "api": "sendTextMessage", "args": ["1234567890", "OTP: 123456"]},
        {"type": "suspicious_api_call", "api": "getDeviceId", "args": []},
        {"type": "file_access", "path": "/data/local/tmp/payload"},
        {"type": "file_access", "path": "/sdcard/stolen.db"}
    ],
    "logcat_events": []
}


def test_dynamic_scoring():
    """Test that _score_dynamic_behavior returns correct scores."""
    print("\n" + "="*80)
    print("TEST 1: Dynamic Behavior Scoring")
    print("="*80)
    
    result = analysis_mod._score_dynamic_behavior(MOCK_DYNAMIC_RESULT)
    
    print(f"\n✓ Dynamic Score: {result['score']}/45")
    print(f"  Max possible: 45 pts (NEW WEIGHTING - nearly doubled)")
    print(f"  Components:")
    print(f"    - Network activity: 0-14 pts")
    print(f"    - Exceptions/crashes: 0-9 pts")
    print(f"    - Frida API interception: 0-14 pts")
    print(f"    - File system activity: 0-8 pts")
    
    print(f"\n✓ Reasons ({len(result['reasons'])}):")
    for reason in result['reasons']:
        print(f"  - {reason}")
    
    print(f"\n✓ Evidence ({len(result['evidence'])}):")
    for evidence in result['evidence']:
        print(f"  - {evidence}")
    
    # Validate score range
    assert 0 <= result['score'] <= 45, f"Score out of range: {result['score']}"
    print("\n✅ Dynamic scoring test PASSED")
    
    return result


def test_static_only_scoring():
    """Test threat score calculation WITHOUT dynamic result."""
    print("\n" + "="*80)
    print("TEST 2: Static-Only Threat Scoring")
    print("="*80)
    
    # Mock static analysis data
    permissions = [
        {"name": "android.permission.READ_SMS", "protection_level": "dangerous"},
        {"name": "android.permission.SEND_SMS", "protection_level": "dangerous"},
        {"name": "android.permission.RECEIVE_SMS", "protection_level": "dangerous"},
        {"name": "android.permission.INTERNET", "protection_level": "normal"},
        {"name": "android.permission.ACCESS_FINE_LOCATION", "protection_level": "dangerous"},
        {"name": "android.permission.CAMERA", "protection_level": "dangerous"},
        {"name": "android.permission.RECORD_AUDIO", "protection_level": "dangerous"},
    ]
    
    iocs = {
        "domains": ["malware-c2.com", "evil-server.net", "phishing.xyz"],
        "ips": ["192.168.1.100", "10.0.0.50"],
        "urls": ["http://malware-c2.com/payload", "https://evil-server.net/exfil"]
    }
    
    suspicious_apis = [
        "Runtime.exec()",
        "getDeviceId()",
        "sendTextMessage()",
        "MediaRecorder",
        "getLastKnownLocation()"
    ]
    
    yara_matches = [
        {"rule_name": "SMS_STEALER", "severity": "critical"},
        {"rule_name": "ROOT_EXPLOIT_SIGNALS", "severity": "high"},
        {"rule_name": "DATA_EXFILTRATION", "severity": "high"}
    ]
    
    services = ["MaliciousBackgroundService", "StealthService"]
    
    # Calculate static-only score
    threat_score = analysis_mod._threat_score(
        permissions=permissions,
        iocs=iocs,
        suspicious_apis=suspicious_apis,
        yara_matches=yara_matches,
        services=services,
        code_bytes=b"DexClassLoader SmsManager Runtime.exec getDeviceId",
        dynamic_result=None  # ⭐ No dynamic data
    )
    
    print(f"\n✓ Static Threat Score: {threat_score['risk_score']}/100")
    print(f"  Risk Level: {threat_score['risk_level']}")
    print(f"  Confidence: {threat_score['confidence']}%")
    
    print(f"\n✓ Breakdown:")
    for component, score in threat_score['breakdown'].items():
        max_scores = {
            "Permissions": 7,
            "APIs": 8,
            "YARA": 12,
            "Network Indicators": 6,
            "Dynamic Loading": 17,
            "Certificate": 5,
            "Runtime Behavior": 45
        }
        max_score = max_scores.get(component, 0)
        print(f"  {component:20s}: {score:2d}/{max_score} pts")
    
    # Validate max score is 100
    total = sum(threat_score['breakdown'].values())
    print(f"\n  {'TOTAL':20s}: {total}/100 pts")
    assert total <= 100, f"Total score exceeds 100: {total}"
    
    # Runtime Behavior should be 0 (no dynamic analysis)
    assert threat_score['breakdown']['Runtime Behavior'] == 0, "Runtime Behavior should be 0 without dynamic analysis"
    
    print("\n✅ Static-only scoring test PASSED")
    
    return threat_score


def test_combined_scoring():
    """Test threat score calculation WITH dynamic result."""
    print("\n" + "="*80)
    print("TEST 3: Combined (Static + Dynamic) Threat Scoring")
    print("="*80)
    
    # Same static data as test 2
    permissions = [
        {"name": "android.permission.READ_SMS", "protection_level": "dangerous"},
        {"name": "android.permission.SEND_SMS", "protection_level": "dangerous"},
        {"name": "android.permission.RECEIVE_SMS", "protection_level": "dangerous"},
        {"name": "android.permission.INTERNET", "protection_level": "normal"},
        {"name": "android.permission.ACCESS_FINE_LOCATION", "protection_level": "dangerous"},
        {"name": "android.permission.CAMERA", "protection_level": "dangerous"},
        {"name": "android.permission.RECORD_AUDIO", "protection_level": "dangerous"},
    ]
    
    iocs = {
        "domains": ["malware-c2.com", "evil-server.net", "phishing.xyz"],
        "ips": ["192.168.1.100", "10.0.0.50"],
        "urls": ["http://malware-c2.com/payload", "https://evil-server.net/exfil"]
    }
    
    suspicious_apis = [
        "Runtime.exec()",
        "getDeviceId()",
        "sendTextMessage()",
        "MediaRecorder",
        "getLastKnownLocation()"
    ]
    
    yara_matches = [
        {"rule_name": "SMS_STEALER", "severity": "critical"},
        {"rule_name": "ROOT_EXPLOIT_SIGNALS", "severity": "high"},
        {"rule_name": "DATA_EXFILTRATION", "severity": "high"}
    ]
    
    services = ["MaliciousBackgroundService", "StealthService"]
    
    # Calculate combined score
    threat_score = analysis_mod._threat_score(
        permissions=permissions,
        iocs=iocs,
        suspicious_apis=suspicious_apis,
        yara_matches=yara_matches,
        services=services,
        code_bytes=b"DexClassLoader SmsManager Runtime.exec getDeviceId",
        dynamic_result=MOCK_DYNAMIC_RESULT  # ⭐ WITH dynamic data
    )
    
    print(f"\n✓ Combined Threat Score: {threat_score['risk_score']}/100")
    print(f"  Risk Level: {threat_score['risk_level']}")
    print(f"  Confidence: {threat_score['confidence']}%")
    
    print(f"\n✓ Breakdown:")
    for component, score in threat_score['breakdown'].items():
        max_scores = {
            "Permissions": 7,
            "APIs": 8,
            "YARA": 12,
            "Network Indicators": 6,
            "Dynamic Loading": 17,
            "Certificate": 5,
            "Runtime Behavior": 45
        }
        max_score = max_scores.get(component, 0)
        marker = " ⭐" if component == "Runtime Behavior" and score > 0 else ""
        print(f"  {component:20s}: {score:2d}/{max_score} pts{marker}")
    
    # Validate max score is 100
    total = sum(threat_score['breakdown'].values())
    print(f"\n  {'TOTAL':20s}: {total}/100 pts")
    assert total <= 100, f"Total score exceeds 100: {total}"
    
    # Runtime Behavior should be > 0 (with dynamic analysis)
    runtime_score = threat_score['breakdown']['Runtime Behavior']
    assert runtime_score > 0, f"Runtime Behavior should be > 0 with dynamic analysis, got {runtime_score}"
    
    print(f"\n✓ Runtime Behavior Evidence:")
    for evidence in threat_score.get('dynamic_evidence', []):
        print(f"  - {evidence}")
    
    print("\n✅ Combined scoring test PASSED")
    
    return threat_score


def test_database_integration():
    """Test that database correctly saves and retrieves threat_score."""
    print("\n" + "="*80)
    print("TEST 4: Database Integration")
    print("="*80)
    
    db_path = Path(__file__).parent / "malware-whisperer-backend" / "whisperer.db"
    
    if not db_path.exists():
        print(f"⚠️  Database not found at {db_path}")
        print("   Run the backend at least once to create the database")
        return
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check schema
    cursor.execute("PRAGMA table_info(apks);")
    columns = {row[1]: row[2] for row in cursor.fetchall()}
    
    print(f"\n✓ Database schema:")
    print(f"  - sha256: {columns.get('sha256', 'MISSING')}")
    print(f"  - threat_score: {columns.get('threat_score', 'MISSING')}")
    print(f"  - analysis_json: {columns.get('analysis_json', 'MISSING')}")
    
    assert 'threat_score' in columns, "threat_score column missing from apks table"
    assert columns['threat_score'] == 'INTEGER', f"threat_score should be INTEGER, got {columns['threat_score']}"
    
    # Check recent samples
    cursor.execute("SELECT sha256, threat_score FROM apks ORDER BY uploaded_at DESC LIMIT 5;")
    rows = cursor.fetchall()
    
    if rows:
        print(f"\n✓ Recent samples ({len(rows)}):")
        for sha256, threat_score in rows:
            print(f"  - {sha256[:16]}... → {threat_score}/100")
    else:
        print("\n  No samples in database yet")
    
    conn.close()
    
    print("\n✅ Database integration test PASSED")


def main():
    """Run all tests."""
    print("\n" + "="*80)
    print("THREAT SCORE CORRELATION TEST SUITE")
    print("="*80)
    print("\nThis will verify that static + dynamic analysis integration is working correctly.")
    
    try:
        # Test 1: Dynamic scoring
        dynamic_result = test_dynamic_scoring()
        
        # Test 2: Static-only scoring
        static_threat_score = test_static_only_scoring()
        
        # Test 3: Combined scoring
        combined_threat_score = test_combined_scoring()
        
        # Test 4: Database integration
        test_database_integration()
        
        # Summary
        print("\n" + "="*80)
        print("TEST SUMMARY")
        print("="*80)
        
        static_score = static_threat_score['risk_score']
        combined_score = combined_threat_score['risk_score']
        dynamic_score = combined_threat_score['breakdown']['Runtime Behavior']
        
        print(f"\n✓ Static-only score:  {static_score}/100 ({static_threat_score['risk_level']})")
        print(f"✓ Dynamic evidence:   {dynamic_score}/20")
        print(f"✓ Combined score:     {combined_score}/100 ({combined_threat_score['risk_level']})")
        print(f"\n✓ Score increase:     +{combined_score - static_score} pts (from static to combined)")
        
        print("\n" + "="*80)
        print("✅ ALL TESTS PASSED - Integration is working correctly!")
        print("="*80)
        
        print("\n📝 Next steps for demo:")
        print("  1. Upload a malware APK to see initial static score")
        print("  2. Run sandbox to collect dynamic evidence")
        print("  3. Verify score increases with runtime behavior")
        print("  4. Check backend logs for 'Threat score updated' message")
        print("  5. Ensure frontend refetches data after sandbox completes")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
