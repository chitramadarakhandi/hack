# Threat Score Correlation - Static + Dynamic

## 🔍 How Threat Scoring Works

### **Initial Upload (Static Analysis Only)**

When you upload an APK:

```
1. Upload APK
   ↓
2. Static Analysis Runs
   - Scans permissions
   - Runs YARA rules
   - Extracts IOCs
   - Detects suspicious APIs
   ↓
3. Initial Threat Score Generated
   - Permissions: X pts
   - APIs: Y pts
   - YARA: Z pts
   - Network: A pts
   - Dynamic Loading: B pts
   - Certificate: C pts
   - Runtime Behavior: 0 pts (NOT RUN YET)
   ↓
4. Score = X + Y + Z + A + B + C (max ~80 pts)
```

**Example Initial Score**: 58 / 100
- Permissions: 9 pts
- APIs: 18 pts
- YARA: 20 pts
- Network: 9 pts
- Dynamic Loading: 2 pts
- **Runtime Behavior: 0 pts** ← Not executed yet

---

### **After Running Sandbox (Dynamic Analysis)**

When you click "Run Sandbox":

```
1. Click "Run Sandbox" button
   ↓
2. Sandbox Executes APK
   - Monitors network activity
   - Tracks API calls (via Frida)
   - Logs exceptions/crashes
   - Records file access
   ↓
3. Dynamic Evidence Collected
   - Contacted domains: 7
   - Runtime exceptions: 5
   - Suspicious API calls: 3
   - Files accessed: 2
   ↓
4. Threat Score RECALCULATED ⭐
   - Gets existing static data from database
   - Adds dynamic evidence scoring
   - Saves updated threat score
   ↓
5. New Score = Static + Dynamic (max 100 pts)
```

**Example Updated Score**: 74 / 100
- Permissions: 9 pts (unchanged)
- APIs: 18 pts (unchanged)
- YARA: 20 pts (unchanged)
- Network: 9 pts (unchanged)
- Dynamic Loading: 2 pts (unchanged)
- **Runtime Behavior: 16 pts** ← **NEW!**

---

## 📊 What Gets Correlated

### **Static Indicators (Capabilities)**:
- **Permissions**: What the app *requests* permission to do
- **APIs**: What code *exists* in the app
- **YARA**: What malware *patterns* are present in code
- **IOCs**: What domains/IPs are *hardcoded* in the app

### **Dynamic Evidence (Actual Behavior)**:
- **Network Activity**: What domains the app *actually contacted* at runtime
- **Exceptions**: What *crashes/errors* occurred
- **API Calls**: What suspicious functions were *actually executed* (via Frida)
- **File Access**: What files were *actually accessed*

### **Correlation = Static + Dynamic**:

| Static Indicator | Dynamic Evidence | Correlation |
|------------------|------------------|-------------|
| Permission: `INTERNET` | Contacted 7 external domains | ✅ **Confirms network capability** |
| API: `AccessibilityService` | Frida: `performClick()` executed | ✅ **Confirms overlay abuse** |
| YARA: `SMS_STEALER` | Network: Sent to `attacker.com` | ✅ **Confirms exfiltration** |
| IOC: `malware-c2.net` | Network: Connected to `malware-c2.net` | ✅ **Confirms C2 communication** |

---

## 🎯 Scoring Breakdown

### **Component 1: Network Activity** (0-6 pts)

| Evidence | Score | Reasoning |
|----------|-------|-----------|
| 5+ external domains contacted | 6 pts | High volume suspicious activity |
| 2-4 external domains | 3 pts | Moderate activity |
| 0-1 domains or only Google/Firebase | 0 pts | Normal behavior |

**Example**: App contacted `evil1.com`, `evil2.com`, `evil3.com`, `evil4.com`, `evil5.com`, `firebase.com`, `googleapis.com`
- Non-framework domains: 5
- Score: **6 pts**

---

### **Component 2: Exceptions/Crashes** (0-4 pts)

| Evidence | Score | Reasoning |
|----------|-------|-----------|
| 5+ runtime exceptions | 4 pts | App unstable or malicious |
| 2-4 exceptions | 2 pts | Some instability |
| 0-1 exceptions | 0 pts | Stable execution |

**Example**: App crashed 5 times trying to exploit device
- Exceptions: 5
- Score: **4 pts**

---

### **Component 3: Frida API Interception** (0-6 pts)

| Evidence | Score | Reasoning |
|----------|-------|-----------|
| 5+ suspicious API calls (exec, root, crypto, SMS, location) | 6 pts | Active malicious behavior |
| 2-4 suspicious calls | 3 pts | Some concerning activity |
| 0-1 calls or no Frida | 0 pts | Normal or not monitored |

**Example**: Frida intercepted `Runtime.exec("su")`, `getDeviceId()`, `sendTextMessage()`
- Suspicious calls: 3
- Score: **3 pts**

---

### **Component 4: File System Activity** (0-4 pts)

| Evidence | Score | Reasoning |
|----------|-------|-----------|
| 10+ files accessed | 4 pts | Extensive file operations |
| 5-9 files accessed | 2 pts | Moderate file access |
| 0-4 files | 0 pts | Minimal activity |

**Example**: App accessed 2 files
- Files: 2
- Score: **0 pts**

---

## 🔄 Flow Diagram

```
┌─────────────────────────────────────────┐
│  UPLOAD APK                              │
│  GET /api/upload                         │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  STATIC ANALYSIS                         │
│  - Permissions: 9 pts                    │
│  - APIs: 18 pts                          │
│  - YARA: 20 pts                          │
│  - Network: 9 pts                        │
│  - Dynamic Loading: 2 pts                │
│  - Runtime Behavior: 0 pts               │
│  SCORE: 58 / 100                         │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  SAVE TO DATABASE                        │
│  db.save_apk_analysis()                  │
│  - threat_score: 58                      │
│  - dynamic_analysis: null                │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  FRONTEND DISPLAYS INITIAL SCORE         │
│  "Threat Score: 58 / 100"                │
│  "Runtime Behavior: Not executed yet"    │
└──────────────┬──────────────────────────┘
               │
               ▼ (User clicks "Run Sandbox")
               │
┌─────────────────────────────────────────┐
│  DYNAMIC ANALYSIS                        │
│  POST /api/sandbox/run/{sha256}          │
│  - Runs APK in emulator                  │
│  - Monitors behavior                     │
│  - Collects evidence                     │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  DYNAMIC EVIDENCE COLLECTED              │
│  - Network: 7 domains                    │
│  - Exceptions: 5 crashes                 │
│  - Frida: 3 suspicious calls             │
│  - Files: 2 accessed                     │
│  DYNAMIC SCORE: 16 pts                   │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  RECALCULATE THREAT SCORE ⭐             │
│  _threat_score(dynamic_result=...)       │
│  - Permissions: 9 pts (unchanged)        │
│  - APIs: 18 pts (unchanged)              │
│  - YARA: 20 pts (unchanged)              │
│  - Network: 9 pts (unchanged)            │
│  - Dynamic Loading: 2 pts (unchanged)    │
│  - Runtime Behavior: 16 pts (NEW)        │
│  NEW SCORE: 74 / 100                     │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  UPDATE DATABASE                         │
│  db.save_apk_analysis()                  │
│  - threat_score: 74 (updated)            │
│  - dynamic_analysis: {...}               │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  FRONTEND REFETCHES DATA                 │
│  GET /api/apks/{sha256}                  │
│  "Threat Score: 74 / 100"                │
│  "Runtime Behavior: 16 pts"              │
│  Shows dynamic evidence list             │
└─────────────────────────────────────────┘
```

---

## 🧪 Example Walkthrough

### **Step 1: Upload Banking Trojan**

```http
POST /api/upload
Content-Type: multipart/form-data

[APK file: banking_trojan.apk]
```

**Response**:
```json
{
  "threat_score": {
    "risk_score": 58,
    "risk_level": "Suspicious",
    "breakdown": {
      "Permissions": 9,
      "APIs": 18,
      "YARA": 20,
      "Network Indicators": 9,
      "Dynamic Loading": 2,
      "Certificate": 0,
      "Runtime Behavior": 0
    },
    "dynamic_evidence": []
  }
}
```

**Frontend shows**: "58 / 100 - Suspicious"

---

### **Step 2: Run Sandbox**

```http
POST /api/sandbox/run/abc123...
```

**Backend executes**:
1. Runs APK in Android emulator
2. Frida hooks API calls
3. Monitors network traffic
4. Logs exceptions

**Evidence collected**:
- Contacted: `evil-c2.com`, `attacker.net`, `phishing.xyz`, `malware.io`, `botnet.org`, `command-server.com`, `exfil.net`
- Crashed: 5 times
- API calls: `Runtime.exec("su")`, `sendTextMessage()`, `getDeviceId()`
- Files: `/data/local/tmp/payload`, `/sdcard/stolen.db`

**Dynamic score calculated**: 6 + 4 + 3 + 0 = **13 pts**

---

### **Step 3: Threat Score Recalculated**

```python
# Backend automatically runs:
updated_threat_score = _threat_score(
    permissions=data["permissions"],
    iocs=data["iocs"],
    suspicious_apis=data["suspicious_apis"],
    yara_matches=data["yara_matches"],
    services=data["components"]["services"],
    code_bytes=b"",
    dynamic_result=sandbox_result  # ⭐ NEW DATA
)

# Result:
# Static: 58 pts (unchanged)
# Dynamic: 13 pts (NEW)
# Total: 71 / 100
```

**Database updated** with new score.

---

### **Step 4: Frontend Refetches**

```http
GET /api/apks/abc123...
```

**Response**:
```json
{
  "threat_score": {
    "risk_score": 71,
    "risk_level": "High Risk",
    "breakdown": {
      "Permissions": 9,
      "APIs": 18,
      "YARA": 20,
      "Network Indicators": 9,
      "Dynamic Loading": 2,
      "Certificate": 0,
      "Runtime Behavior": 13
    },
    "dynamic_evidence": [
      "Contacted 7 external domains during runtime",
      "5 runtime exceptions/crashes",
      "3 suspicious API calls intercepted"
    ]
  }
}
```

**Frontend shows**: "71 / 100 - High Risk" ⭐ **UPDATED!**

---

## ✅ What To Tell Judges

**Q: "What does the threat score measure?"**
- Static score (0-80): What malicious *capabilities* exist in the code
- Dynamic score (0-20): What malicious *behavior* was actually observed at runtime
- Total (0-100): Combined assessment of capability + behavior

**Q: "Why does the score change after sandbox runs?"**
- Initial score is based on code analysis only (what *could* happen)
- After sandbox: we add runtime evidence (what *did* happen)
- Runtime confirmation increases confidence and score

**Q: "What if score doesn't increase?"**
- Clean apps: Runtime score stays 0 (no suspicious behavior)
- Dormant malware: May not execute malicious code in short sandbox run
- Static analysis still catches the threat indicators

**Q: "Can malware hide from dynamic analysis?"**
- Yes, if it detects emulator or waits for specific triggers
- That's why we use BOTH static + dynamic analysis
- Static catches the code patterns, dynamic confirms execution

---

**End of Document**
