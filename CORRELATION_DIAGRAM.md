# 🔍 Threat Score Correlation - Visual Diagram

## 📊 Complete Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│  PHASE 1: UPLOAD & STATIC ANALYSIS                           │
└─────────────────────────────────────────────────────────────┘

    User uploads APK
           │
           ▼
    ┌─────────────────┐
    │  APK File       │
    │  banking.apk    │
    └────────┬────────┘
             │
             ▼
    ┌─────────────────────────────────────────────────────┐
    │  STATIC ANALYSIS (Code Scanning)                    │
    ├─────────────────────────────────────────────────────┤
    │  • Extract permissions (READ_SMS, SEND_SMS, etc.)   │
    │  • Scan for suspicious APIs (Runtime.exec, etc.)    │
    │  • Run YARA rules (SMS_STEALER, ROOT_EXPLOIT)       │
    │  • Extract IOCs (malware-c2.com, 192.168.1.100)     │
    │  • Check dynamic loading (DexClassLoader)           │
    └────────┬────────────────────────────────────────────┘
             │
             ▼
    ┌─────────────────────────────────────────────────────┐
    │  THREAT SCORE CALCULATION (Static Only)             │
    ├─────────────────────────────────────────────────────┤
    │  Component              Score    Max    Status      │
    │  ─────────────────────  ─────    ───    ──────      │
    │  Permissions              9       12    ✓ Found     │
    │  APIs                    18       18    ✓ Found     │
    │  YARA                    20       25    ✓ Matched   │
    │  Network Indicators       9       10    ✓ Found     │
    │  Dynamic Loading          2       15    ✓ Found     │
    │  Certificate              0       10    ✗ Clean     │
    │  Runtime Behavior         0       20    ⏸ Not run   │
    │  ─────────────────────  ─────    ───               │
    │  TOTAL                   58      100    Suspicious  │
    └────────┬────────────────────────────────────────────┘
             │
             ▼
    ┌─────────────────────────────────────────────────────┐
    │  SAVE TO DATABASE                                   │
    │  • SHA256: abc123def456...                          │
    │  • Threat Score: 58/100                             │
    │  • Risk Level: Suspicious                           │
    │  • Dynamic Analysis: null (not run yet)             │
    └────────┬────────────────────────────────────────────┘
             │
             ▼
    ┌─────────────────────────────────────────────────────┐
    │  FRONTEND DISPLAYS INITIAL SCORE                    │
    │                                                      │
    │  Threat Score: 58 / 100 (Suspicious)                │
    │                                                      │
    │  Breakdown:                                          │
    │  ■■■■■■■■■□ Permissions         9/12                │
    │  ■■■■■■■■■■ APIs               18/18                │
    │  ■■■■■■■■□□ YARA               20/25                │
    │  ■■■■■■■■■□ Network             9/10                │
    │  ■□□□□□□□□□ Dynamic Loading     2/15                │
    │  □□□□□□□□□□ Certificate         0/10                │
    │  □□□□□□□□□□ Runtime Behavior    0/20 ⏸              │
    │                                                      │
    │  [Run Sandbox] ← User clicks this                   │
    └─────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────┐
│  PHASE 2: SANDBOX EXECUTION & DYNAMIC ANALYSIS               │
└─────────────────────────────────────────────────────────────┘

    User clicks "Run Sandbox"
           │
           ▼
    ┌─────────────────────────────────────────────────────┐
    │  ANDROID EMULATOR SANDBOX                           │
    ├─────────────────────────────────────────────────────┤
    │  1. Install APK on emulator                         │
    │  2. Attach Frida instrumentation                    │
    │  3. Launch app and monitor for 30-60 seconds        │
    │  4. Collect evidence:                               │
    │     • Network traffic (domains contacted)           │
    │     • API calls intercepted (Frida hooks)           │
    │     • Exceptions/crashes (logcat)                   │
    │     • File system access (I/O monitoring)           │
    └────────┬────────────────────────────────────────────┘
             │
             ▼
    ┌─────────────────────────────────────────────────────┐
    │  DYNAMIC EVIDENCE COLLECTED                         │
    ├─────────────────────────────────────────────────────┤
    │  Network Activity:                                  │
    │  ✓ evil1.com                                        │
    │  ✓ evil2.com                                        │
    │  ✓ malware-c2.net                                   │
    │  ✓ phishing.xyz                                     │
    │  ✓ attacker.io                                      │
    │  ✓ botnet.org                                       │
    │  ✓ command-server.com                               │
    │  → 7 external domains contacted                     │
    │                                                      │
    │  Runtime Exceptions:                                │
    │  ✓ RuntimeException: Failed to exploit              │
    │  ✓ SecurityException: Permission denied             │
    │  ✓ NullPointerException                             │
    │  ✓ IllegalStateException                            │
    │  ✓ OutOfMemoryError                                 │
    │  → 5 crashes/errors detected                        │
    │                                                      │
    │  API Calls (Frida Interception):                    │
    │  ✓ Runtime.exec("su")                               │
    │  ✓ sendTextMessage("...", "OTP: 123456")           │
    │  ✓ getDeviceId()                                    │
    │  → 3 suspicious API calls intercepted               │
    │                                                      │
    │  File System:                                       │
    │  ✓ /data/local/tmp/payload                          │
    │  ✓ /sdcard/stolen.db                                │
    │  → 2 files accessed                                 │
    └────────┬────────────────────────────────────────────┘
             │
             ▼
    ┌─────────────────────────────────────────────────────┐
    │  DYNAMIC BEHAVIOR SCORING                           │
    ├─────────────────────────────────────────────────────┤
    │  Component              Evidence        Score  Max  │
    │  ─────────────────────  ──────────      ─────  ───  │
    │  Network Activity       7 domains         6     6   │
    │  Exceptions/Crashes     5 errors          4     4   │
    │  API Interception       3 suspicious      3     6   │
    │  File Access            2 files           0     4   │
    │  ─────────────────────  ──────────      ─────  ───  │
    │  DYNAMIC TOTAL                           13    20   │
    └────────┬────────────────────────────────────────────┘
             │
             ▼
    ┌─────────────────────────────────────────────────────┐
    │  RETRIEVE EXISTING STATIC DATA FROM DATABASE        │
    │  • Permissions: 9 pts                               │
    │  • APIs: 18 pts                                     │
    │  • YARA: 20 pts                                     │
    │  • Network: 9 pts                                   │
    │  • Dynamic Loading: 2 pts                           │
    │  • Certificate: 0 pts                               │
    └────────┬────────────────────────────────────────────┘
             │
             ▼
    ┌─────────────────────────────────────────────────────┐
    │  RECALCULATE THREAT SCORE (Static + Dynamic) ⭐     │
    ├─────────────────────────────────────────────────────┤
    │  Component              Score    Max    Status      │
    │  ─────────────────────  ─────    ───    ──────      │
    │  Permissions              9       12    (unchanged) │
    │  APIs                    18       18    (unchanged) │
    │  YARA                    20       25    (unchanged) │
    │  Network Indicators       9       10    (unchanged) │
    │  Dynamic Loading          2       15    (unchanged) │
    │  Certificate              0       10    (unchanged) │
    │  Runtime Behavior        13       20    ⭐ NEW!     │
    │  ─────────────────────  ─────    ───               │
    │  TOTAL                   71      100    High Risk   │
    │                                                      │
    │  Score increased: 58 → 71 (+13 pts) ⭐              │
    └────────┬────────────────────────────────────────────┘
             │
             ▼
    ┌─────────────────────────────────────────────────────┐
    │  UPDATE DATABASE                                    │
    │  • SHA256: abc123def456...                          │
    │  • Threat Score: 71/100 (updated from 58)           │
    │  • Risk Level: High Risk (updated from Suspicious)  │
    │  • Dynamic Analysis: {...evidence...}               │
    └────────┬────────────────────────────────────────────┘
             │
             ▼
    ┌─────────────────────────────────────────────────────┐
    │  FRONTEND REFETCHES & DISPLAYS UPDATED SCORE        │
    │                                                      │
    │  Threat Score: 71 / 100 (High Risk) ⭐              │
    │                                                      │
    │  Breakdown:                                          │
    │  ■■■■■■■■■□ Permissions         9/12                │
    │  ■■■■■■■■■■ APIs               18/18                │
    │  ■■■■■■■■□□ YARA               20/25                │
    │  ■■■■■■■■■□ Network             9/10                │
    │  ■□□□□□□□□□ Dynamic Loading     2/15                │
    │  □□□□□□□□□□ Certificate         0/10                │
    │  ■■■■■■■□□□ Runtime Behavior   13/20 ⭐ NEW!        │
    │                                                      │
    │  Runtime Evidence:                                  │
    │  ✓ Contacted 7 external domains during runtime      │
    │  ✓ 5 runtime exceptions/crashes                     │
    │  ✓ 3 suspicious API calls intercepted               │
    │                                                      │
    │  Risk increased from Suspicious → High Risk ⭐      │
    └─────────────────────────────────────────────────────┘


┌─────────────────────────────────────────────────────────────┐
│  CORRELATION SUMMARY                                         │
└─────────────────────────────────────────────────────────────┘

    STATIC INDICATORS          DYNAMIC EVIDENCE         CORRELATION
    (What code CAN do)         (What it DID do)         (Proof)
    ──────────────────         ────────────────         ───────────

    READ_SMS permission   →    No SMS activity      →   ⚠️  Dormant
    SEND_SMS permission   →    No SMS activity      →   ⚠️  Dormant
    
    INTERNET permission   →    7 domains contacted →   ✅ CONFIRMED
    Network IOCs found    →    7 domains contacted →   ✅ CONFIRMED
    
    Runtime.exec API      →    exec("su") called   →   ✅ CONFIRMED
    Root exploit YARA     →    exec("su") called   →   ✅ CONFIRMED
    
    getDeviceId API       →    getDeviceId called  →   ✅ CONFIRMED
    
    MediaRecorder API     →    No recording        →   ⚠️  Not triggered
    
    5 crashes detected    →    Exploit failed      →   ⚠️  Unstable
    
    ───────────────────────────────────────────────────────────
    
    VERDICT: High Risk (71/100)
    
    Static analysis found malicious capabilities (58/100)
    Dynamic analysis CONFIRMED malicious behavior (+13 pts)
    Correlation proves this is NOT a false positive ✓


┌─────────────────────────────────────────────────────────────┐
│  COMPARISON: BEFORE vs AFTER                                 │
└─────────────────────────────────────────────────────────────┘

    BEFORE SANDBOX (Static Only)      AFTER SANDBOX (Static + Dynamic)
    ────────────────────────────       ──────────────────────────────

    Score: 58/100                      Score: 71/100 (+13 pts) ⭐
    Risk: Suspicious                   Risk: High Risk ⭐
    Confidence: 80%                    Confidence: 90% (+10%) ⭐
    
    Evidence:                          Evidence:
    • 7 dangerous permissions          • Same static evidence
    • 5 suspicious APIs                • PLUS runtime confirmation:
    • 3 YARA matches                     - 7 domains contacted
    • 3 IOCs (domains)                   - 5 runtime crashes
    • 2 IOCs (IPs)                       - 3 API calls intercepted
    
    Question:                          Answer:
    "Is this a false positive?"        "No - we proved it executes
                                        malicious behavior" ✓


┌─────────────────────────────────────────────────────────────┐
│  KEY TAKEAWAY                                                │
└─────────────────────────────────────────────────────────────┘

    Static Analysis = "This app CAN do bad things"
                      (Capabilities in code)
                      
    Dynamic Analysis = "This app DID do bad things"
                       (Actual behavior observed)
                       
    Correlation = "We proved it's malicious"
                  (Static indicators + Runtime evidence)
                  
    Result = Higher confidence, lower false positives ✓
```

---

## 📈 Score Contribution Breakdown

```
STATIC ANALYSIS (0-80 pts)
├─ Permissions (0-12 pts)
│  └─ Context-aware: Expected vs Unexpected for app category
│
├─ APIs (0-18 pts)
│  └─ Correlation-based: API + Permission + Background + Network
│
├─ YARA (0-25 pts)
│  └─ Composite rules: 2-3 indicators required per match
│
├─ Network Indicators (0-10 pts)
│  └─ Weight varies: Higher if suspicious context, lower if clean
│
├─ Dynamic Loading (0-15 pts)
│  └─ Context-dependent: Flagged if combined with other threats
│
└─ Certificate (0-10 pts)
   └─ Known malware signers or correlation with other samples

DYNAMIC ANALYSIS (0-20 pts) ⭐
├─ Network Activity (0-6 pts)
│  └─ Non-framework domains: 5+ = 6 pts, 2-4 = 3 pts, 0-1 = 0 pts
│
├─ Exceptions/Crashes (0-4 pts)
│  └─ Runtime errors: 5+ = 4 pts, 2-4 = 2 pts, 0-1 = 0 pts
│
├─ API Interception (0-6 pts)
│  └─ Frida hooks: 5+ = 6 pts, 2-4 = 3 pts, 0-1 = 0 pts
│
└─ File System Activity (0-4 pts)
   └─ Files accessed: 10+ = 4 pts, 5-9 = 2 pts, 0-4 = 0 pts

TOTAL: 0-100 pts (Static 80 + Dynamic 20)
```

---

## 🎯 Demo Talking Points

### **Point 1: Two-Phase Analysis**
"We don't just scan code—we run it in a sandbox to prove it's malicious."

### **Point 2: Correlation Reduces False Positives**
"Static analysis says 'this app CAN do bad things.' Dynamic confirms 'it DID do bad things.'"

### **Point 3: Transparent Scoring**
"Every score point is backed by specific evidence. We show exactly what we found."

### **Point 4: Real-Time Updates**
"Watch the score increase as we confirm static indicators with runtime behavior."

---

## 📊 Example Scenarios

### **Scenario 1: Clean App**
```
Static:  25/100 (normal permissions, no suspicious patterns)
Dynamic:  0/20  (no malicious runtime behavior)
Total:   25/100 (Low Risk) ✓
```

### **Scenario 2: Dormant Malware**
```
Static:  65/100 (suspicious code patterns found)
Dynamic:  0/20  (malware detected emulator, stayed dormant)
Total:   65/100 (Suspicious) ⚠️
Note: Static analysis still caught it!
```

### **Scenario 3: Active Malware** ⭐
```
Static:  58/100 (malicious capabilities in code)
Dynamic: 13/20  (contacted C2, intercepted SMS, executed root)
Total:   71/100 (High Risk) ✅
Note: Correlation proves it's NOT a false positive!
```

---

**Use this diagram to explain the correlation during your demo!**
