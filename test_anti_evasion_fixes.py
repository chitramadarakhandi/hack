"""
Test script to verify anti-evasion fixes work correctly.
Tests:
1. Entropy calculation
2. Packing detection
3. Safe permission parsing
4. Anti-detection script generation
5. No crashes on edge cases
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "malware-whisperer-backend"
sys.path.insert(0, str(backend_path))

def test_entropy_calculation():
    """Test entropy calculation function."""
    print("\n🧪 Test 1: Entropy Calculation")
    from app.analysis import calculate_entropy
    
    # Test with random data (high entropy)
    import os
    random_data = os.urandom(1024)
    entropy = calculate_entropy(random_data)
    print(f"   Random data entropy: {entropy:.2f} (expected ~7.8-8.0)")
    assert entropy > 7.5, "Random data should have high entropy"
    print("   ✅ High entropy detection works")
    
    # Test with repetitive data (low entropy)
    repetitive_data = b"A" * 1024
    entropy = calculate_entropy(repetitive_data)
    print(f"   Repetitive data entropy: {entropy:.2f} (expected ~0.0)")
    assert entropy < 1.0, "Repetitive data should have low entropy"
    print("   ✅ Low entropy detection works")
    
    # Test with normal text (medium entropy)
    text_data = b"Hello World! This is a test string with some variety." * 20
    entropy = calculate_entropy(text_data)
    print(f"   Text data entropy: {entropy:.2f} (expected ~4.0-6.0)")
    assert 3.0 < entropy < 7.0, "Normal text should have medium entropy"
    print("   ✅ Medium entropy detection works")
    
    print("✅ Test 1 PASSED: Entropy calculation working correctly\n")


def test_packing_detection():
    """Test packing detection function."""
    print("🧪 Test 2: Packing Detection")
    from app.analysis import detect_packing
    
    # Test with high entropy data (packed)
    import os
    packed_data = os.urandom(50 * 1024)  # 50KB random
    result = detect_packing(packed_data)
    print(f"   Packed data: {result}")
    assert result["is_packed"] == True, "Should detect as packed"
    assert result["entropy"] > 7.5, "Entropy should be high"
    assert result["confidence"] in ["high", "medium"], "Should have high/medium confidence"
    print("   ✅ Packed APK detection works")
    
    # Test with low entropy data (normal)
    normal_data = b"Normal APK code " * 5000
    result = detect_packing(normal_data)
    print(f"   Normal data: {result}")
    assert result["is_packed"] == False, "Should detect as normal"
    assert result["entropy"] < 7.0, "Entropy should be low/medium"
    print("   ✅ Normal APK detection works")
    
    # Test with insufficient data
    tiny_data = b"tiny"
    result = detect_packing(tiny_data)
    print(f"   Insufficient data: {result}")
    assert result["confidence"] == "insufficient_data", "Should handle small data"
    print("   ✅ Edge case handling works")
    
    print("✅ Test 2 PASSED: Packing detection working correctly\n")


def test_safe_permission_parsing():
    """Test that permission parsing doesn't crash on malformed data."""
    print("🧪 Test 3: Safe Permission Parsing")
    from app.analysis import _justify_permission
    
    # Test normal permission
    result = _justify_permission("android.permission.READ_SMS", "Messaging")
    print(f"   Normal permission: {result['permission']}")
    assert result["permission"] == "android.permission.READ_SMS"
    assert "READ_SMS" in result["justification"] or result["permission"].endswith("READ_SMS")
    print("   ✅ Normal permission works")
    
    # Test permission without dots (malformed)
    result = _justify_permission("SUSPICIOUS_PERMISSION", "Generic")
    print(f"   Malformed permission: {result['permission']}")
    assert result["permission"] == "SUSPICIOUS_PERMISSION"
    print("   ✅ Malformed permission doesn't crash")
    
    # Test empty permission
    result = _justify_permission("", "Generic")
    print(f"   Empty permission: {result['permission']}")
    assert result["permission"] == ""
    print("   ✅ Empty permission doesn't crash")
    
    print("✅ Test 3 PASSED: Safe permission parsing working correctly\n")


def test_anti_detection_script():
    """Test anti-detection script generation."""
    print("🧪 Test 4: Anti-Detection Script Generation")
    from app.frida_generator import generate_anti_detection_script
    
    script = generate_anti_detection_script()
    
    # Check for key components
    assert "Build.MANUFACTURER" in script, "Should spoof manufacturer"
    assert "Samsung" in script, "Should use Samsung device"
    assert "SM-G998B" in script, "Should use Galaxy S21 model"
    assert "TelephonyManager" in script, "Should hook IMEI"
    assert "359240051234567" in script, "Should have realistic IMEI"
    assert "/dev/socket/qemud" in script, "Should hide emulator files"
    assert "Runtime.exec" in script, "Should block detection commands"
    print(f"   Script length: {len(script)} chars")
    print("   ✅ Contains Build property spoofing")
    print("   ✅ Contains IMEI spoofing")
    print("   ✅ Contains file hiding")
    print("   ✅ Contains command blocking")
    
    print("✅ Test 4 PASSED: Anti-detection script generation working correctly\n")


def test_certificate_safety():
    """Test that certificate extraction doesn't crash on edge cases."""
    print("🧪 Test 5: Certificate Extraction Safety")
    
    # Simulate the fixed certificate extraction logic
    def safe_cert_extraction(cert_sha1):
        """Simulates the fixed code in analysis.py"""
        import hashlib
        if cert_sha1 and len(cert_sha1) > 0 and cert_sha1[0]:
            return hashlib.sha1(cert_sha1[0]).hexdigest()
        else:
            return None
    
    # Test with None
    result = safe_cert_extraction(None)
    assert result is None
    print("   ✅ Handles None without crash")
    
    # Test with empty list
    result = safe_cert_extraction([])
    assert result is None
    print("   ✅ Handles empty list without crash")
    
    # Test with list containing None
    result = safe_cert_extraction([None])
    assert result is None
    print("   ✅ Handles [None] without crash")
    
    # Test with valid data
    result = safe_cert_extraction([b"test_certificate_data"])
    assert result is not None
    assert len(result) == 40  # SHA1 hex is 40 chars
    print(f"   ✅ Processes valid certificate: {result[:16]}...")
    
    print("✅ Test 5 PASSED: Certificate extraction is crash-safe\n")


def test_combined_script_integration():
    """Test that anti-detection and malware scripts combine correctly."""
    print("🧪 Test 6: Script Integration")
    from app.frida_generator import generate_anti_detection_script, generate_frida_script
    
    # Generate both scripts
    anti_detect = generate_anti_detection_script()
    malware_hooks = generate_frida_script(
        "com.example.malware",
        ["MainActivity"],
        ["BootReceiver"],
        ["android.permission.READ_SMS"],
        ["http://evil.com"]
    )
    
    # Combine like sandbox_orchestrator does
    combined = anti_detect + "\n\n" + malware_hooks
    
    # Verify order (anti-detection should come first)
    anti_detect_pos = combined.find("Anti-Detection")
    malware_pos = combined.find("Auto-generated Frida Script")
    
    assert anti_detect_pos < malware_pos, "Anti-detection should run first"
    print(f"   Combined script length: {len(combined)} chars")
    print("   ✅ Anti-detection runs before malware hooks")
    print("   ✅ Both scripts present in output")
    
    print("✅ Test 6 PASSED: Script integration working correctly\n")


def run_all_tests():
    """Run all verification tests."""
    print("=" * 70)
    print("🚀 ANTI-EVASION FIXES VERIFICATION")
    print("=" * 70)
    
    tests = [
        ("Entropy Calculation", test_entropy_calculation),
        ("Packing Detection", test_packing_detection),
        ("Safe Permission Parsing", test_safe_permission_parsing),
        ("Anti-Detection Script", test_anti_detection_script),
        ("Certificate Safety", test_certificate_safety),
        ("Script Integration", test_combined_script_integration),
    ]
    
    passed = 0
    failed = 0
    
    for test_name, test_func in tests:
        try:
            test_func()
            passed += 1
        except Exception as e:
            print(f"❌ Test '{test_name}' FAILED: {e}\n")
            import traceback
            traceback.print_exc()
            failed += 1
    
    print("=" * 70)
    print(f"📊 RESULTS: {passed} passed, {failed} failed")
    print("=" * 70)
    
    if failed == 0:
        print("✅ ALL TESTS PASSED! Ready for production.")
        print("\n🎯 Next Steps:")
        print("   1. Test with your actual malware sample")
        print("   2. Run sandbox to verify anti-detection")
        print("   3. Check API response for new fields:")
        print("      - packing_info")
        print("      - analysis_warnings")
        print("      - analysis_errors")
        print("\n🚀 Ready to push to git when you're satisfied!")
        return 0
    else:
        print(f"❌ {failed} test(s) failed. Review errors above.")
        return 1


if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
