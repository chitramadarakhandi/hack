# The Malware Whisperer - Comprehensive Security Analysis Documentation

> **Complete A-Z Guide**: YARA Rules, Threat Scoring, Security Features, and Analysis Pipeline

---

## Table of Contents

1. [YARA Rules - Complete Threat Detection Catalog](#1-yara-rules---complete-threat-detection-catalog)
2. [Threat Score Calculation - Complete Formula](#2-threat-score-calculation---complete-formula)
3. [Security Features - A-Z Implementation](#3-security-features---a-z-implementation)
4. [Analysis Pipeline Overview](#4-analysis-pipeline-overview)

---

## 1. YARA Rules - Complete Threat Detection Catalog

The Malware Whisperer uses **16 YARA rules** to detect malicious patterns in APK files. Each rule scans raw APK bytes for specific signatures of malware families and dangerous behaviors.

### Implementation Details
- **Engine**: Pure-Python regex patterns (no external YARA binary required)
- **Fallback**: Native YARA-python support if installed (provides richer metadata)
- **Execution**: Scans all APK bytes including DEX code, manifest, resources

---

### 1.1 Critical Severity Rules (10+ pts each)

#### **RULE 1: SMS_STEALER**
**Description**: Reads incoming SMS messages — typical OTP / banking trojan behaviour

**Severity**: `CRITICAL` (10 pts)

**Tags**: `banking`, `sms`, `otp`

**Detection Patterns**:
- `READ_SMS` permission
- `RECEIVE_SMS` permission
- `SmsMessage` class usage
- `getMessageBody()` API call

**What it detects**: Banking trojans that steal one-time passwords (OTP) and 2FA codes from SMS messages

**MITRE ATT&CK**: T1412 - Access SMS Mail (Credential Access)

---

#### **RULE 2: ACCESSIBILITY_ABUSE**
**Description**: Registers an AccessibilityService — used for overlay attacks and click-jacking

**Severity**: `CRITICAL` (10 pts)

**Tags**: `overlay`, `accessibility`, `banking`


**Detection Patterns**:
- `BIND_ACCESSIBILITY_SERVICE` permission
- `AccessibilityService` class reference
- `onAccessibilityEvent()` callback

**What it detects**: Malware that uses accessibility services to read screen content, click buttons automatically, and perform overlay attacks on banking apps

**MITRE ATT&CK**: T1411 - Phishing Overlays (Defense Evasion)

---

#### **RULE 3: DEVICE_ADMIN**
**Description**: Requests device administrator privileges — used for persistence and anti-removal

**Severity**: `CRITICAL` (10 pts)

**Tags**: `persistence`, `device-admin`

**Detection Patterns**:
- `BIND_DEVICE_ADMIN` permission
- `DeviceAdminReceiver` class
- `onDisableRequested()` callback

**What it detects**: Malware that gains device admin rights to prevent uninstallation and persist on the device

**MITRE ATT&CK**: T1406 - Device Administrator Privileges (Persistence)

---

#### **RULE 4: DYNAMIC_DEX_LOADING**
**Description**: Loads DEX code at runtime — common in droppers and multi-stage malware

**Severity**: `CRITICAL` (10 pts)

**Tags**: `dropper`, `dynamic-code`

**Detection Patterns**:
- `DexClassLoader` API
- `PathClassLoader` API
- `loadDex()` method
- `dalvik.system` package references

**What it detects**: Multi-stage malware that downloads and executes additional malicious code after installation

**MITRE ATT&CK**: T1407 - Dynamic Code Execution (Execution)

---

#### **RULE 5: ROOT_EXPLOIT_SIGNALS**
**Description**: Executes shell commands with root privileges (privilege escalation indicator)

**Severity**: `CRITICAL` (10 pts)

**Tags**: `root`, `privilege-escalation`

**Detection Patterns** (Composite Rule):
- **Execution**: `Runtime.getRuntime().exec` or `ProcessBuilder`
- **Root Binary**: `/system/bin/su`, `/system/xbin/su`, or `\bsu\b`
- **Privilege Manipulation**: `chmod`, `chown`, `remount`, `mount`
- **Superuser Packages**: `com.noshufou.android.su`, `supersu`, `superuser`

**Condition**: Triggers if superuser packages detected OR (execution + root binary) OR (root binary + privilege manipulation)

**What it detects**: Malware attempting to gain root access for full device control

**MITRE ATT&CK**: T1404 - Privilege Escalation

---

#### **RULE 6: CRYPTO_RANSOMWARE**
**Description**: Performs file encryption combined with directory traversal and file modification

**Severity**: `CRITICAL` (10 pts)

**Tags**: `ransomware`, `crypto`

**Detection Patterns** (Composite Rule):
- **Cryptography**: `Cipher.getInstance`, `javax.crypto`, `AES/CBC`, `SecretKeySpec`
- **File Traversal**: `listFiles`, `File.list`
- **File Modification**: `FileOutputStream`, `delete`, `renameTo`
- **Ransom Artifacts**: `.locked`, `ransom`, `instruction`, `.crypt`

**Condition**: (Crypto APIs + File Traversal/Modification) OR Ransom artifacts present

**What it detects**: Ransomware that encrypts user files and demands payment for decryption

**MITRE ATT&CK**: T1411 - Encrypt Files (Impact)

---

### 1.2 High Severity Rules (6 pts each)

#### **RULE 7: IMEI_EXFILTRATION**
**Description**: Reads device IMEI / subscriber ID — used for device fingerprinting and C2 registration

**Severity**: `HIGH` (6 pts)

**Tags**: `fingerprinting`, `exfiltration`


**Detection Patterns**:
- `getDeviceId()` API call
- `getSubscriberId()` API call
- `getSimSerialNumber()` API call
- `getImei()` API call

**What it detects**: Malware collecting unique device identifiers for tracking or C2 server registration

**MITRE ATT&CK**: T1430 - Location Tracking / Device Fingerprinting (Discovery)

---

#### **RULE 8: CONTACT_HARVESTING**
**Description**: Reads the contacts database — used in spam-spreading worms

**Severity**: `HIGH` (6 pts)

**Tags**: `exfiltration`, `contacts`

**Detection Patterns**:
- `READ_CONTACTS` permission
- `ContactsContract` API usage
- `CONTENT_URI.*Contacts` pattern

**What it detects**: Worms and spyware that steal contact lists to spread via SMS or email

**MITRE ATT&CK**: T1409 - Access Contact List (Collection)

---

#### **RULE 9: KEYLOGGER_SIGNALS**
**Description**: Captures input events and transmits them in the background (keylogger indicator)

**Severity**: `HIGH` (6 pts)

**Tags**: `keylogger`, `credential-theft`

**Detection Patterns** (Composite Rule):
- **Listener**: `onKeyDown`, `onTextChanged`, `onKey`, `dispatchKeyEvent`
- **Persistence**: `AccessibilityService`, `InputMethodService`, `BIND_INPUT_METHOD`, `BIND_ACCESSIBILITY_SERVICE`
- **Transmission**: `HttpClient`, `HttpURLConnection`, `okhttp`, `Retrofit`, `URL.openConnection`, `Socket`, `sendTextMessage`
- **Credential Collection**: `password`, `credential`, `login`, `username`, `keylog`

**Condition**: Listener + Persistence + (Transmission OR Credential Collection)

**What it detects**: Keyloggers that capture typed passwords and send them to attackers

**MITRE ATT&CK**: T1405 - Input Capture (Credential Access)

---

#### **RULE 10: AUDIO_RECORDING**
**Description**: Records microphone audio — spyware indicator

**Severity**: `HIGH` (6 pts)

**Tags**: `spyware`, `audio`

**Detection Patterns**:
- `RECORD_AUDIO` permission
- `MediaRecorder` API usage
- `AudioRecord` API usage

**What it detects**: Spyware that secretly records conversations and phone calls

**MITRE ATT&CK**: T1429 - Audio Capture (Collection)

---

#### **RULE 11: SCREEN_OVERLAY**
**Description**: Draws over other apps (SYSTEM_ALERT_WINDOW) — phishing overlay attack

**Severity**: `HIGH` (6 pts)

**Tags**: `overlay`, `phishing`, `banking`

**Detection Patterns**:
- `SYSTEM_ALERT_WINDOW` permission
- `TYPE_APPLICATION_OVERLAY` constant
- `TYPE_SYSTEM_ALERT` constant

**What it detects**: Banking trojans that display fake login screens over legitimate banking apps

**MITRE ATT&CK**: T1411 - Phishing Overlays (Defense Evasion)

---

#### **RULE 12: FIREBASE_C2**
**Description**: Uses Firebase Cloud Messaging for C2 remote control commands

**Severity**: `HIGH` (6 pts)

**Tags**: `c2`, `firebase`, `rat`

**Detection Patterns** (Composite Rule):
- **Firebase**: `firebase/messaging`, `FirebaseMessagingService`
- **Listener**: `onMessageReceived`
- **Commands**: `command`, `payload`, `cmd`, `execute`, `shell`, `runTask`
- **Transmission**: `Socket`, `HttpURLConnection`, `HttpClient`, `okhttp`, `Retrofit`

**Condition**: Firebase + Listener + (Commands OR Transmission)

**What it detects**: Remote Access Trojans (RATs) using Firebase push notifications for command and control

**MITRE ATT&CK**: T1421 - Command and Control

---

#### **RULE 13: SELF_INSTALL_PACKAGES**
**Description**: Installs other APKs without user interaction — dropper behaviour

**Severity**: `HIGH` (6 pts)

**Tags**: `dropper`, `persistence`

**Detection Patterns**:
- `REQUEST_INSTALL_PACKAGES` permission
- `installPackage()` method
- `ACTION_INSTALL_PACKAGE` intent

**What it detects**: Dropper malware that installs additional malicious apps in the background

**MITRE ATT&CK**: T1406 - Abuse Device Administrator Privileges (Persistence)

---

#### **RULE 14: CALL_INTERCEPTION**
**Description**: Intercepts or redirects outgoing phone calls — USSD fraud indicator

**Severity**: `HIGH` (6 pts)

**Tags**: `fraud`, `call-interception`

**Detection Patterns**:
- `PROCESS_OUTGOING_CALLS` permission
- `NEW_OUTGOING_CALL` broadcast receiver
- `setResultData()` method (call redirection)

**What it detects**: Fraud malware that intercepts USSD banking codes or redirects premium-rate calls

**MITRE ATT&CK**: T1433 - Access Call Log (Collection)

---

#### **RULE 15: DATA_EXFILTRATION**
**Description**: Accesses user databases or device state and transmits them to external servers in the background

**Severity**: `HIGH` (6 pts)

**Tags**: `exfiltration`, `spyware`

**Detection Patterns** (Composite Rule):
- **Sensitive Access**: `READ_CONTACTS`, `ACCESS_FINE_LOCATION`, `READ_SMS`, `getDeviceId`
- **Persistence**: `RECEIVE_BOOT_COMPLETED`, `BackgroundService`, `Service`
- **Transmission**: `Socket`, `HttpURLConnection`, `HttpClient`, `okhttp`, `Retrofit`

**Condition**: At least 2 categories matched

**What it detects**: Spyware that collects sensitive data and sends it to remote servers

**MITRE ATT&CK**: Multi-TTP (Collection + Exfiltration)

---

### 1.3 Medium Severity Rules (3 pts)

#### **RULE 16: LOCATION_TRACKING**
**Description**: Reads precise GPS location — stalkerware / RAT indicator

**Severity**: `MEDIUM` (3 pts)

**Tags**: `spyware`, `location`

**Detection Patterns**:
- `ACCESS_FINE_LOCATION` permission
- `getLastKnownLocation()` API call
- `requestLocationUpdates()` API call
- `LocationManager` API usage

**What it detects**: Stalkerware and spyware that tracks the victim's physical location

**MITRE ATT&CK**: T1430 - Location Tracking (Discovery)

---

## 2. Threat Score Calculation - Complete Formula

The Malware Whisperer calculates a **0-100 threat score** using multi-factor analysis with context-aware scoring.

### 2.1 Score Components (Max Points)

| Component | Max Points | Description |
|-----------|-----------|-------------|
| **Permissions** | 15 pts | Context-aware dangerous permission scoring |
| **Suspicious APIs** | 20 pts | Correlation-based API threat detection |
| **Composite Findings** | 25 pts | YARA + multi-signature behavior patterns |
| **Network Indicators** | 10 pts | IOCs (domains, IPs, URLs) |
| **Dynamic Loading** | 20 pts | Runtime DEX execution capabilities |
| **Certificate** | 10 pts | Signing certificate reputation (reserved) |
| **TOTAL** | **100 pts** | Final threat score (capped at 100) |

---

### 2.2 Detailed Scoring Breakdown

#### **Component 1: Permissions (Max 15 pts)**

**Context-Aware Scoring**: Permissions are scored based on whether they match the app's inferred category.

**App Category Inference**:
- **Messaging**: SMS permissions + SMS APIs
- **Social**: Contacts + Media permissions
- **Navigation**: Location permissions/APIs
- **Media**: Audio/Camera permissions
- **Browser**: WebView APIs
- **Finance**: Biometric + KeyGenParameterSpec
- **Utility**: ≤5 permissions, no sensitive access
- **Generic**: Fallback category


**Scoring Rules**:
- **Expected Permission (0 pts)**: Permission matches app category → Generates **Note**
- **Low-Weight Indicator (2 pts)**: Messaging app with SMS permissions → Still somewhat suspicious
- **Unexpected Permission (1 pt)**: Dangerous permission not expected for category
- **Unexpected High-Risk (4 pts)**: `BIND_ACCESSIBILITY_SERVICE`, `BIND_DEVICE_ADMIN`, `SYSTEM_ALERT_WINDOW`, `REQUEST_INSTALL_PACKAGES`

**Max Score**: 15 pts (capped)

**Example**:
```
Navigation app with ACCESS_FINE_LOCATION → 0 pts (Expected)
Navigation app with READ_SMS → 1 pt (Unexpected)
Navigation app with BIND_ACCESSIBILITY_SERVICE → 4 pts (Unexpected High-Risk)
```

---

#### **Component 2: Suspicious APIs (Max 20 pts)**

**Correlation-Based Detection**: APIs are only suspicious when combined with execution context.

**Capability Flags**:
- `has_background_service`: App registers background services
- `has_network_transmission`: IOCs present (domains/IPs)
- `has_root_indicator`: Root binary references in code
- `has_overlay`: `SYSTEM_ALERT_WINDOW` permission

**Scoring Rules**:

| API | Context | Score | Reasoning |
|-----|---------|-------|-----------|
| `MediaRecorder` | Background + Network | **20 pts** | Stealth audio recording |
| `MediaRecorder` | Standalone | **2 pts** | Standard audio recording |
| `getDeviceId()` | With Network | **3 pts** | Device fingerprinting with exfiltration |
| `getDeviceId()` | Standalone | **0 pts** | Observation only |
| `exec()` / `Runtime.getRuntime()` | With Root | **20 pts** | Shell execution + privilege escalation |
| `exec()` | Standalone | **2 pts** | Standard command execution |
| `AccessibilityService` | With Overlay/Background | **20 pts** | Accessibility abuse pattern |
| `AccessibilityService` | Standalone | **5 pts** | Registered capability |
| `getLastKnownLocation()` | Background + Network | **15 pts** | Stealth location tracking |
| `getLastKnownLocation()` | Expected Category | **0 pts** | Navigation/Social app |
| `getLastKnownLocation()` | Standalone | **2 pts** | Basic location retrieval |

**Max Score**: 20 pts (capped)

---

#### **Component 3: Composite Findings - YARA + Behavior Patterns (Max 25 pts)**

**Composite Findings Engine**: Combines multiple signatures into high-confidence threat classifications.

**5 Composite Patterns**:

1. **ROOT_EXPLOIT**
   - **Categories**: System Command Execution + Root Binary Access + Privilege Manipulation + Superuser Packages
   - **Tiers**: 
     - Strong Static Correlation (3+ matched) → 20 pts
     - Suspicious Activity (2 matched) → 10 pts
     - Weak Indicator (1 matched) → 3 pts
     - Observation (0 matched) → 0 pts

2. **KEYLOGGER**
   - **Categories**: Keyboard Event Listener + Input Method/Accessibility Service + Network Transceiver + Credential Harvest Keywords
   - **Tiers**:
     - Strong Static Correlation (4 matched) → 20 pts
     - Suspicious Activity (3 matched) → 10 pts
     - Weak Indicator (2 matched) → 3 pts
     - Observation (0-1 matched) → 0 pts

3. **RANSOMWARE**
   - **Categories**: Cryptography API + File Traversal + File Modification + Ransom Keywords
   - **Tiers**:
     - Strong Static Correlation (3+ matched) → 20 pts
     - Suspicious Activity (2 matched) → 10 pts
     - Weak Indicator (1 matched) → 3 pts
     - Observation (0 matched) → 0 pts

4. **FIREBASE_C2**
   - **Categories**: Firebase Service + Message Listener + Command Keywords + Active Network
   - **Tiers**: Same as above

5. **SMS_STEALER**
   - **Categories**: SMS Permissions + SMS APIs + Background Service + Network Transmission
   - **Tiers**: Same as above

**YARA Match Bonus**: Each YARA rule adds points based on severity:
- Critical: +10 pts
- High: +6 pts
- Medium: +3 pts

**Max Score**: 25 pts (capped from composite findings + YARA bonuses)

---

#### **Component 4: Network Indicators (Max 10 pts)**

**Context-Aware IOC Scoring**: Network indicators are weighted by suspicious behavior context.

**Suspicious Behavior Context**: `yara_risk >= 16` OR `api_risk > 10`

**Scoring Rules**:

| Indicator Type | Suspicious Context | Standard Context |
|----------------|-------------------|------------------|
| Non-Firebase Domain | +3 pts each | +0.1 pts each |
| IP Address | +3 pts each | +0.1 pts each |
| Firebase Domain | +3 pts each | +0.5 pts each |

**Max Score**: 10 pts (capped)

**Example**:
```
Low-risk app with 5 domains → 0.5 pts (Standard context)
High-risk app with 5 domains → 15 pts → Capped at 10 pts (Suspicious context)
```

**Firebase Special Handling**: Firebase is common infrastructure, so it receives lower weight unless combined with other threats.

---

#### **Component 5: Dynamic Loading (Max 20 pts)**

**DEX Runtime Execution Detection**: Identifies multi-stage malware capabilities.

**Detection**: Checks for `Dynamic Code Loading` in observed capabilities (`DexClassLoader`, `PathClassLoader`)

**Scoring Rules**:
- **Suspicious Context** (YARA ≥16 or API >10): **8 pts** → "Dynamic code loading in suspicious context"
- **Standard Context**: **2 pts** → "Dynamic DEX loading for app virtualization / feature delivery"

**Max Score**: 20 pts (Note: Current implementation caps at 8 pts, reserved for future enhancements)

---

#### **Component 6: Certificate Reputation (Max 10 pts)**

**Status**: Reserved for future implementation

**Planned Features**:
- Self-signed certificate detection
- Known malware signer blacklist
- Certificate validity checks

**Current Score**: 0 pts

---

### 2.3 Risk Level Mapping

The final threat score (0-100) maps to four risk levels:

| Score Range | Risk Level | Description |
|-------------|-----------|-------------|
| **0-29** | Low Risk | Standard application profile, no active malware behaviors |
| **30-59** | Suspicious | Some concerning patterns detected, requires investigation |
| **60-84** | High Risk | Multiple malware indicators present, likely malicious |
| **85-100** | Likely Malicious | Strong evidence of malware with multiple attack vectors |

---

### 2.4 Confidence Scoring

**Confidence Level (0-100%)**: Measures reliability based on independent indicator diversity.

**Active Indicators** (threshold requirements):
- Permissions ≥ 8 pts
- APIs > 10 pts
- YARA > 5 pts
- Network > 5 pts
- Dynamic DEX > 10 pts

**Confidence Calculation**:

| Active Indicators | Base Confidence | Notes |
|-------------------|----------------|-------|
| **0 indicators** | 0-35% | Low confidence: `10 + (signal_count × 2)` |
| **1 indicator** | 25-45% | Single-source: YARA=45%, API=35%, Other=25% |
| **2 indicators** | 55-65% | Two sources: YARA+API=65%, Other=55% |
| **3 indicators** | 80% | Multiple independent sources |
| **4 indicators** | 90% | High confidence from diverse signals |
| **5+ indicators** | 95% | Very high confidence across all categories |

**Conflict Penalty**: -15% confidence if high-severity patterns (RANSOMWARE, KEYLOGGER, SMS_STEALER) match without expected execution behaviors (missing 2+ key categories).

---

### 2.5 Complete Scoring Example

**Scenario**: Banking Trojan APK

**Detected Capabilities**:
- Permissions: `BIND_ACCESSIBILITY_SERVICE` (4 pts), `SYSTEM_ALERT_WINDOW` (4 pts), `READ_SMS` (unexpected, 1 pt) = **9 pts**
- APIs: `AccessibilityService` + Overlay + Background = **20 pts**
- YARA: `ACCESSIBILITY_ABUSE` (10 pts), `SMS_STEALER` (10 pts) = **20 pts** (capped at 25 with composites)
- Network: 3 C2 domains in suspicious context = 3×3 = **9 pts**
- Dynamic Loading: Not detected = **0 pts**
- Certificate: Not implemented = **0 pts**

**Total Score**: 9 + 20 + 20 + 9 + 0 + 0 = **58 pts**

**Risk Level**: **Suspicious** (30-59 range)


**Active Indicators**: Permissions (9≥8✓), APIs (20>10✓), YARA (20>5✓), Network (9>5✓) = **4 indicators**

**Confidence**: **90%** (4 active indicators)

**Evidence Used**:
- Dangerous Permission: `BIND_ACCESSIBILITY_SERVICE`
- Dangerous Permission: `SYSTEM_ALERT_WINDOW`
- Dangerous Permission: `READ_SMS`
- Suspicious API: `AccessibilityService`
- YARA signature: `ACCESSIBILITY_ABUSE`
- YARA signature: `SMS_STEALER`
- IOC domain: `malicious-c2.net`
- IOC domain: `attacker-panel.com`
- IOC domain: `exfil-server.xyz`

**Analyst Notes**:
- "Accessibility service abuse pattern detected (AccessibilityService + Overlay/Background)"
- "External network indicators present in a suspicious context"

**Risk Contributors**:
- "Unexpected high-risk permission: BIND_ACCESSIBILITY_SERVICE"
- "Unexpected high-risk permission: SYSTEM_ALERT_WINDOW"
- "Accessibility service abuse pattern"
- "External Network Sockets"

---

## 3. Security Features - A-Z Implementation

### 3.1 Authentication & Authorization

#### **A. Admin Access Control**
- **Implementation**: API key-based authentication via `ADMIN_ACCESS_KEY` environment variable
- **Location**: `malware-whisperer-backend/app/main.py`
- **Protection**: All `/api/*` endpoints (except `/health`, `/api/auth/login`) require authentication
- **Method**: Bearer token validation with JWT

#### **B. JWT (JSON Web Tokens)**
- **Implementation**: HS256 algorithm with configurable secret (`JWT_SECRET_KEY`)
- **Expiration**: 24-hour token lifetime
- **Storage**: HttpOnly cookies + Authorization header support
- **Validation**: Signature verification on every protected endpoint


#### **C. Cookie Security**
- **HttpOnly**: Enabled to prevent XSS access to session cookies
- **Secure Flag**: Enforced in production (HTTPS only)
- **SameSite**: Configurable (`lax` in dev, `none` in production)
- **Path**: Scoped to `/` root
- **Max-Age**: 24 hours (86400 seconds)

#### **D. WebSocket Ticket System**
- **Purpose**: Prevents long-lived tokens in WebSocket URLs
- **Implementation**: Short-lived (30 seconds), single-use tickets
- **Storage**: SQLite with expiration timestamps
- **Flow**: Client requests ticket → Uses once for WS connection → Ticket deleted

---

### 3.2 CSRF Protection

#### **E. Origin Validation**
- **Implementation**: Checks `Origin` header against whitelist
- **Fallback**: Validates `Referer` header if Origin missing
- **Scope**: All state-changing methods (`POST`, `PUT`, `DELETE`)
- **Configuration**: `ALLOWED_ORIGINS` environment variable + regex patterns
- **Response**: 403 Forbidden if origin validation fails

#### **F. Same-Origin Policy Enforcement**
- **Default Origins** (Development):
  - `http://localhost:5173`
  - `http://localhost:5174`
  - `http://localhost:4173`
  - `http://127.0.0.1:5173`
  - `http://127.0.0.1:5174`
- **Production**: Must configure explicit allowed origins

---

### 3.3 Input Validation & Sanitization

#### **G. File Upload Protection**
- **Size Limits**:
  - APK files: 200 MB default (configurable via `MAX_APK_SIZE_MB`)
  - PCAP files: 50 MB default (configurable via `MAX_PCAP_MB`)
  - C2 request bodies: 64 KB (configurable via `MAX_C2_BODY_KB`)
- **Extension Validation**: Whitelist-based suffix checking
- **Streaming**: Chunk-based upload (1 MB chunks) to prevent memory exhaustion

#### **H. Path Traversal Prevention**
- **Sanitization**: Strips directory components from filenames
- **Method**: `Path(filename).name` extracts only basename
- **Protection**: Prevents `../../etc/passwd` style attacks
- **Location**: `_stream_upload_to_disk()` function


#### **I. IOC Extraction Filtering**
- **IP Validation**: Excludes private, loopback, multicast, link-local, unspecified addresses
- **DNS Server Filtering**: Excludes public DNS (8.8.8.8, 1.1.1.1, 9.9.9.9, etc.)
- **Domain Validation**:
  - TLD validation against known valid TLDs
  - Rejects framework namespaces (android.*, androidx.*, java.*, com.google.*)
  - Rejects XML schemas and standard libraries
  - Length limits (max 253 chars, segments 1-63 chars)
  - Character set validation (a-z, 0-9, hyphen, dot only)
- **URL Parsing**: Safe URL parsing with error handling

---

### 3.4 Rate Limiting

#### **J. Request Rate Limiting**
- **Library**: slowapi (Flask-Limiter port for FastAPI)
- **Key Function**: `get_remote_address` (IP-based)
- **Limits**:
  - Login endpoint: `5/minute`
  - Other endpoints: Configurable per-route
- **Configuration**: `RATELIMIT_ENABLED` environment variable
- **Response**: 429 Too Many Requests with `Retry-After` header

---

### 3.5 Security Headers

#### **K. X-Content-Type-Options**
- **Value**: `nosniff`
- **Purpose**: Prevents MIME-sniffing attacks
- **Scope**: All responses

#### **L. X-Frame-Options**
- **Value**: `DENY`
- **Purpose**: Prevents clickjacking via iframe embedding
- **Scope**: All responses

#### **M. Referrer-Policy**
- **Value**: `no-referrer`
- **Purpose**: Prevents leaking internal URLs in Referer header
- **Scope**: All responses

#### **N. Permissions-Policy**
- **Value**: `camera=(), microphone=(), geolocation=()`
- **Purpose**: Disables browser feature access
- **Scope**: All responses

#### **O. Content-Security-Policy (CSP)**
- **Value**: `default-src 'none'; frame-ancestors 'none'`
- **Purpose**: Blocks all resource loading and iframe embedding
- **Scope**: All API responses (API-only backend)


#### **P. Strict-Transport-Security (HSTS)**
- **Value**: `max-age=31536000; includeSubDomains`
- **Purpose**: Forces HTTPS for 1 year
- **Condition**: Only enabled when `COOKIE_SECURE=true` (production)
- **Scope**: All responses

---

### 3.6 CORS (Cross-Origin Resource Sharing)

#### **Q. CORS Configuration**
- **Allowed Origins**: Configurable whitelist + regex pattern support
- **Credentials**: `allow_credentials=True` for cookie support
- **Methods**: `GET`, `POST`, `PUT`, `DELETE`, `PATCH`, `OPTIONS`
- **Headers**: `Authorization`, `Content-Type`
- **Preflight**: Automatic OPTIONS handling via middleware

---

### 3.7 Environment & Secrets Management

#### **R. Production Secret Enforcement**
- **Detection**: `RENDER` environment variable or `ENV=production`
- **Required Secrets** (Production):
  - `ADMIN_ACCESS_KEY` (must not be default value)
  - `JWT_SECRET_KEY` (must not be default value)
  - `AUDIT_HMAC_KEY` (must not be default value)
- **Validation**: Startup fails if production secrets are missing or use defaults
- **Development Fallbacks**: Allows default secrets in non-production

#### **S. .env File Loading**
- **Library**: python-dotenv
- **Files**:
  - `.env` (base configuration)
  - `.env.local` (overrides for local development)
- **Example**: `.env.example` provided for documentation
- **Security**: `.env` files excluded from Git via `.gitignore`

---

### 3.8 Data Storage Security

#### **T. SQLite Database**
- **Location**: `malware-whisperer-backend/malware.db`
- **Isolation**: Per-backend instance (no shared database)
- **Schema**: Structured tables for APK metadata, C2 beacons, DNS queries
- **Prepared Statements**: All queries use parameterized SQL (no string interpolation)

#### **U. HMAC Audit Logging**
- **Purpose**: Tamper-proof audit trail for C2 beacons
- **Algorithm**: HMAC-SHA256
- **Key**: `AUDIT_HMAC_KEY` environment variable
- **Application**: Beacon signatures stored alongside data


#### **V. File Cleanup & Retention**
- **Upload Retention**: Configurable via `KEEP_UPLOADS` (default: 20 files)
- **Automatic Cleanup**: Old uploads deleted on new file upload
- **Report Retention**: Configurable via `KEEP_REPORTS` (default: true)
- **Job Directory Cleanup**: Temporary analysis directories deleted after completion

---

### 3.9 Analysis Security

#### **W. Timeout Protection**
- **Analysis Timeout**: 180 seconds default (configurable via `ANALYSIS_TIMEOUT_SECONDS`)
- **Bundletool Timeout**: 120 seconds (configurable via `BUNDLETOOL_TIMEOUT_SEC`)
- **Purpose**: Prevents resource exhaustion from malformed APKs

#### **X. Subprocess Safety**
- **Apktool Execution**: Timeout-protected subprocess calls
- **Bundletool Execution**: Sandboxed Java process with output capture
- **Error Handling**: Captures stderr/stdout, returns safe error messages
- **Resource Limits**: Memory and time constraints on external tools

#### **Y. Cache Security**
- **Implementation**: diskcache library
- **Location**: `.cache/` directory
- **Purpose**: Speeds up re-analysis of same APKs
- **Key**: SHA-256 hash of APK file
- **Isolation**: Per-backend instance

---

### 3.10 Network Security

#### **Z. DNS Sinkhole**
- **Purpose**: Intercepts malware DNS queries during dynamic analysis
- **Protocol**: UDP/53 DNS server
- **Response**: Returns sinkhole IP for all queries
- **Logging**: Records all DNS requests to SQLite
- **Configuration**: Can be disabled via `DISABLE_DNS_SINKHOLE=true`

#### **AA. Egress Isolation**
- **Purpose**: Prevents malware from contacting real C2 servers
- **Implementation**: Firewall rules (iptables on Linux)
- **Scope**: Applied to Android emulator network
- **Logs**: All blocked outbound connections logged

---

### 3.11 Error Handling & Information Disclosure

#### **AB. Safe Error Messages**
- **User-Facing**: Generic error messages (no stack traces)
- **Logging**: Detailed errors logged server-side only
- **HTTP Status Codes**: Proper status codes (400, 401, 403, 413, 500)
- **Example**: "File exceeds maximum size" instead of internal exception details


#### **AC. Sensitive Data Redaction**
- **APK Paths**: Temporary paths scrubbed from API responses
- **Package Info**: Internal file paths converted to filenames only
- **Dynamic Results**: Sandbox artifacts marked as deleted, paths removed
- **JWT Secrets**: Never logged or returned in responses

---

### 3.12 Dependency Security

#### **AD. Androguard**
- **Version**: Latest stable (declared in requirements.txt)
- **Purpose**: Real APK parsing (manifest, certificates, permissions)
- **Security**: Pure-Python implementation, no native code execution

#### **AE. FastAPI + Uvicorn**
- **FastAPI**: Modern async framework with built-in validation
- **Uvicorn**: ASGI server with production-grade performance
- **Security**: Type validation via Pydantic, automatic OpenAPI docs

#### **AF. Cryptography Library**
- **Purpose**: JWT signing, HMAC audit logs
- **Algorithm**: Industry-standard HS256 for JWT
- **No Custom Crypto**: Uses well-tested libraries only

---

## 4. Analysis Pipeline Overview

### 4.1 Static Analysis Flow

```
1. File Upload (with size + extension validation)
   ↓
2. SHA-256 Hash Calculation
   ↓
3. Cache Check (skip analysis if already processed)
   ↓
4. APK/AAB/Bundle Detection & Extraction
   ↓
5. Androguard Parsing:
   - Package name, version, app label
   - Signing certificate (subject, issuer, validity)
   - Permissions (with danger classification)
   - Services, receivers, providers, activities
   - Native libraries (.so files)
   ↓
6. Code Extraction:
   - Extract raw DEX bytecode
   - Optional: Apktool smali decompilation
   ↓
7. IOC Extraction:
   - Regex scan for URLs, IPs, domains
   - Validation & filtering (removes framework noise)
   ↓
8. YARA Scanning:
   - 16 rules executed against raw bytes
   - Matched patterns + metadata collected
   ↓
9. Suspicious API Detection:
   - Pattern matching in bytecode
   - Framework detection (okhttp, Firebase, Retrofit)
   ↓
10. Threat Score Calculation:
    - Multi-factor scoring (permissions + APIs + YARA + IOCs)
    - Context-aware weights
    - Confidence calculation
    ↓
11. Result Storage (SQLite + Cache)
    ↓
12. Response Returned (JSON format)
```

---

### 4.2 Dynamic Analysis Flow (Sandbox)

```
1. Install Plan Resolution:
   - Detect APK type (single, split bundle, AAB)
   - Extract base APK + split APKs if needed
   - Filter splits by emulator ABI
   ↓
2. Emulator Boot:
   - Android Virtual Device (AVD) startup
   - Firewall rules applied (egress isolation)
   - DNS sinkhole activated
   ↓
3. APK Installation:
   - Single APK: `adb install`
   - Split APKs: `adb install-multiple`
   - Verification: Check package installed
   ↓
4. Frida Instrumentation:
   - Attach to target process
   - Load JavaScript hooks:
     * Network API interception
     * File system monitoring
     * Crypto API tracking
     * Shell command detection
     * SMS/Call interception
   ↓
5. App Launch:
   - Start main activity via `adb shell am start`
   - Monitor for crashes
   ↓
6. Runtime Monitoring (30-120 seconds):
   - Frida events logged (API calls, parameters)
   - DNS queries intercepted (logged to SQLite)
   - Network connections blocked (logged)
   - Screenshot captures (optional)
   ↓
7. Interactive Mode (if enabled):
   - WebSocket connection to frontend
   - Real-time event streaming
   - Manual interaction support
   ↓
8. Teardown:
   - Stop app process
   - Extract logs (`adb logcat`)
   - Parse Frida events
   - Clean emulator state
   ↓
9. Result Aggregation:
   - Network events
   - File access patterns
   - Crypto operations
   - Exception traces
   ↓
10. Storage & Response:
    - Events saved to SQLite
    - Combined with static analysis
    - Returned to frontend
```

---

### 4.3 Deception Layer (C2 Honeypot)

```
1. Malware Connects to Fake C2:
   - DNS sinkhole redirects all domains to localhost
   - Flask fake C2 server accepts connections
   ↓
2. C2 Request Interception:
   - HTTP/HTTPS requests logged
   - Request body, headers, method captured
   - Parsed IOCs extracted (domains, IPs from payload)
   ↓
3. Beacon Storage:
   - Logged to SQLite with HMAC signature
   - Timestamp, malware package name, payload
   ↓
4. Response Generation:
   - Fake commands returned (no real C2 interaction)
   - Keeps malware "alive" for observation
   ↓
5. Trigger Analysis:
   - Deception triggers identified:
     * First contact timestamp
     * Command types received
     * Exfiltration attempts
   ↓
6. Frontend Display:
   - Real-time beacon notifications
   - Deception page shows all intercepted traffic
   - Correlation with uploaded APK
```

---

### 4.4 Report Generation

```
1. Forensic PDF Report:
   - Executive summary
   - Threat score breakdown
   - YARA matches with descriptions
   - IOCs table (URLs, IPs, domains)
   - Permissions analysis
   - Certificate details
   - Dynamic analysis results (if available)
   ↓
2. AI Officer Brief (if Gemini API configured):
   - Natural language summary
   - Risk assessment in plain English
   - Attack scenario reconstruction
   - Recommended mitigations
   ↓
3. JSON Export:
   - Complete analysis data
   - Machine-readable format
   - Suitable for SIEM integration
```

---

## 5. Observed Capabilities & Frameworks

### 5.1 Detected Frameworks

The analysis engine identifies the following frameworks in APK bytecode:

| Framework | Detection Pattern | Purpose |
|-----------|------------------|---------|
| **okhttp3** | `okhttp3` (case-insensitive) | HTTP client library |
| **retrofit2** | `retrofit2` | REST API client |
| **dagger** | `dagger` | Dependency injection |
| **gson** | `google/gson` | JSON serialization |
| **firebase** | `firebase/messaging`, `firebase/database` | Push notifications, cloud storage |
| **androidx** | `androidx/core`, `androidx/appcompat` | Modern Android framework |
| **compose** | `androidx/compose` | Jetpack Compose UI |
| **kotlin** | `kotlin/jvm` | Kotlin runtime |

---

### 5.2 Observed Capabilities

The threat scoring engine tracks these behavioral capabilities:

1. **Camera Access** - `CAMERA` permission or `android.hardware.camera2` API
2. **Audio Recording** - `RECORD_AUDIO` permission or `MediaRecorder`/`AudioRecord` API
3. **Contacts Access** - `READ_CONTACTS` permission or `ContactsContract` API
4. **Location Tracking** - Location permissions or `LocationManager` API
5. **SMS Interception** - SMS permissions or `SmsMessage` API
6. **Background Service Execution** - Registered services in manifest
7. **Dynamic Code Loading** - `DexClassLoader` or `PathClassLoader`
8. **File Traversal & Access** - `listFiles` or `File.list` APIs
9. **Cryptography API** - `Cipher.getInstance` usage
10. **System Command Execution** - `Runtime.getRuntime().exec` or `ProcessBuilder`

---

## 6. MITRE ATT&CK Mapping

The Malware Whisperer maps detected behaviors to MITRE ATT&CK for Mobile framework:

| Technique ID | Name | Tactic | Detection Trigger |
|--------------|------|--------|-------------------|
| **T1412** | Access SMS Mail | Credential Access | READ_SMS, RECEIVE_SMS, SMS_STEALER |
| **T1430** | Location Tracking | Discovery | ACCESS_FINE_LOCATION, getLastKnownLocation() |
| **T1429** | Audio Capture | Collection | RECORD_AUDIO, MediaRecorder |
| **T1411** | Phishing Overlays | Defense Evasion | SYSTEM_ALERT_WINDOW, SCREEN_OVERLAY |
| **T1406** | Device Administrator Privileges | Persistence | BIND_DEVICE_ADMIN, DEVICE_ADMIN |
| **T1409** | Access Contact List | Collection | READ_CONTACTS, CONTACT_HARVESTING |
| **T1407** | Dynamic Code Execution | Execution | DexClassLoader, DYNAMIC_DEX_LOADING |
| **T1426** | Camera Capture | Collection | CAMERA permission |
| **T1404** | Privilege Escalation | Privilege Escalation | Root exploits, su binaries |
| **T1433** | Access Call Log | Collection | CALL_INTERCEPTION |
| **T1405** | Input Capture | Credential Access | KEYLOGGER_SIGNALS |
| **T1421** | Command and Control | Command and Control | FIREBASE_C2 |

---

## 7. Configuration Reference

### 7.1 Environment Variables

#### **Authentication**
- `ADMIN_ACCESS_KEY` - Admin API key (required in production)
- `JWT_SECRET_KEY` - JWT signing secret (required in production)
- `AUDIT_HMAC_KEY` - Beacon audit log HMAC key (required in production)
- `DISABLE_AUTH` - Disable authentication (default: `true` in dev, `false` in production)

#### **File Upload**
- `MAX_APK_SIZE_MB` - Max APK upload size (default: 200 MB)
- `MAX_PCAP_MB` - Max PCAP upload size (default: 50 MB)
- `MAX_C2_BODY_KB` - Max C2 request body size (default: 64 KB)
- `KEEP_UPLOADS` - Number of uploads to retain (default: 20)
- `KEEP_REPORTS` - Keep generated reports (default: true)

#### **Analysis**
- `ANALYSIS_TIMEOUT_SECONDS` - Static analysis timeout (default: 180)
- `BUNDLETOOL_TIMEOUT_SEC` - AAB conversion timeout (default: 120)
- `BUNDLETOOL_JAR` - Path to bundletool.jar (optional)
- `TEMP_DIR` - Temporary directory for analysis (default: `./tmp`)

#### **Security**
- `ALLOWED_ORIGINS` - Comma-separated CORS origins
- `ALLOWED_ORIGIN_REGEX` - Regex pattern for CORS origins
- `COOKIE_SECURE` - Enable secure cookies (default: true in production)
- `COOKIE_SAMESITE` - Cookie SameSite policy (default: `lax` in dev, `none` in prod)
- `RATELIMIT_ENABLED` - Enable rate limiting (default: true)


#### **Dynamic Analysis**
- `SANDBOX_PROVIDER` - Sandbox implementation (default: `auto`)
- `DISABLE_DNS_SINKHOLE` - Disable DNS sinkhole (default: false)
- `ANDROID_HOME` - Android SDK path
- `ANDROID_AVD_HOME` - AVD storage path

#### **AI Features**
- `GEMINI_API_KEY` - Google Gemini API key for AI officer briefs (optional)

#### **Production Detection**
- `RENDER` - Render.com deployment indicator
- `ENV` - Environment name (`production` enforces security)

---

## 8. Key Implementation Files

### 8.1 Backend Core

| File | Purpose | Lines of Code |
|------|---------|---------------|
| `app/analysis.py` | Static analysis engine, threat scoring | ~2,100 |
| `app/yara_rules.py` | YARA rule definitions, pattern matching | ~1,500 |
| `app/main.py` | FastAPI app, security middleware, authentication | ~2,800 |
| `app/db.py` | SQLite database operations | ~800 |
| `app/sandbox.py` | Dynamic analysis orchestration | ~1,500 |
| `app/reports.py` | PDF report generation | ~600 |
| `app/ai_brief.py` | Gemini AI integration | ~400 |
| `app/dns_sinkhole.py` | DNS interception server | ~300 |
| `app/pcap_parser.py` | PCAP file parsing | ~400 |
| `app/behavior_log.py` | Frida event processing | ~500 |

### 8.2 Frontend Core

| File | Purpose |
|------|---------|
| `src/pages/UploadPage.tsx` | APK upload interface |
| `src/pages/AnalysisPage.tsx` | Static analysis results display |
| `src/pages/DeceptionPage.tsx` | C2 beacon monitoring |
| `src/pages/SandboxPage.tsx` | Dynamic analysis controls |
| `src/pages/ReportsPage.tsx` | Generated report downloads |
| `src/components/ThreatScoreCard.tsx` | Threat score visualization |
| `src/components/YaraMatchList.tsx` | YARA results display |
| `src/components/IOCTable.tsx` | Network indicators table |

---

## 9. Testing Coverage

### 9.1 Backend Tests

**Location**: `malware-whisperer-backend/tests/`

**Test Count**: 140+ unit tests

**Coverage**:
- ✅ YARA rule matching
- ✅ IOC extraction and filtering
- ✅ Threat score calculation
- ✅ Permission risk scoring
- ✅ API correlation detection
- ✅ Composite findings engine
- ✅ Bundle/AAB extraction
- ✅ Emulator boot and installation
- ✅ Frida script injection
- ✅ DNS sinkhole functionality
- ✅ WebSocket ticket system
- ✅ HMAC audit logging


**Test Framework**: pytest

**Run Command**: `pytest tests/ -v`

---

## 10. Summary

### 10.1 What Makes This System Secure?

1. **Real Analysis, No Simulation**: Uses Androguard for actual APK parsing, not fake data
2. **Multi-Layer Detection**: 16 YARA rules + API correlation + composite findings
3. **Context-Aware Scoring**: Permissions weighted by app category, not blanket penalties
4. **Production-Grade Auth**: JWT + CSRF + Origin validation + Rate limiting
5. **Input Validation**: Path traversal protection, size limits, extension validation
6. **Security Headers**: HSTS, CSP, X-Frame-Options, etc.
7. **Sandboxed Execution**: Egress isolation + DNS sinkhole for dynamic analysis
8. **Audit Trail**: HMAC-signed beacon logs for tamper detection
9. **Safe Error Handling**: No stack traces or internal paths leaked
10. **140+ Tests**: Comprehensive unit test coverage

---

### 10.2 Threat Detection Capabilities

**Static Analysis**:
- ✅ 16 malware family patterns (banking trojans, ransomware, spyware, RATs)
- ✅ Dangerous permission analysis (context-aware)
- ✅ Suspicious API detection (correlation-based)
- ✅ IOC extraction (URLs, IPs, domains with noise filtering)
- ✅ Certificate validation
- ✅ Native library enumeration
- ✅ MITRE ATT&CK mapping

**Dynamic Analysis**:
- ✅ Frida instrumentation (network, file, crypto APIs)
- ✅ DNS query interception
- ✅ Network traffic blocking (egress isolation)
- ✅ Screenshot capture
- ✅ Exception tracking
- ✅ Interactive mode (real-time WebSocket streaming)

**Deception Layer**:
- ✅ Fake C2 server (HTTP/HTTPS honeypot)
- ✅ DNS sinkhole (redirects all domains)
- ✅ Beacon logging with HMAC audit
- ✅ Trigger detection (first contact, command types)

---

### 10.3 For Hackathon Judges

**Key Differentiators**:

1. **Technical Honesty**: Every output comes from real analysis (Androguard, YARA, Frida), not hardcoded demos
2. **Sophisticated Scoring**: Context-aware multi-factor threat model with confidence levels
3. **Production Security**: JWT auth, CSRF protection, rate limiting, security headers — enterprise-grade
4. **Deception Technology**: Active C2 honeypot with DNS sinkhole, not passive analysis
5. **Real-World Ready**: 140+ tests, error handling, timeout protection, configurable limits


**Demo Flow** (Recommended):
1. Upload real malware APK → Show static analysis with threat score breakdown
2. Navigate to Analysis page → Highlight YARA matches, IOCs, permissions
3. Run dynamic sandbox → Show real-time Frida events, DNS queries
4. Check Deception page → Demonstrate C2 beacon interception
5. Generate PDF report → Show forensic-grade output

---

### 10.4 Known Limitations & Future Work

**Current Limitations**:
1. Certificate reputation scoring not yet implemented (reserved 10 pts)
2. Dynamic analysis requires Android SDK + emulator setup
3. AI officer briefs require Gemini API key (optional feature)
4. PCAP parsing available but not fully integrated with UI

**Planned Enhancements**:
1. VirusTotal API integration for hash reputation
2. Certificate blacklist/whitelist matching
3. ML-based threat classification (complement YARA rules)
4. Multi-APK batch analysis
5. REST API for SOAR/SIEM integration

---

## Appendix A: Quick Reference Tables

### A.1 Threat Score Risk Levels

| Score | Level | Color Code | Judge Interpretation |
|-------|-------|------------|---------------------|
| 0-29 | Low Risk | 🟢 Green | Clean app, standard permissions |
| 30-59 | Suspicious | 🟡 Yellow | Some red flags, needs investigation |
| 60-84 | High Risk | 🟠 Orange | Multiple malware indicators |
| 85-100 | Likely Malicious | 🔴 Red | Strong malware evidence |

### A.2 YARA Severity Points

| Severity | Points | Example Rules |
|----------|--------|---------------|
| Critical | 10 pts | SMS_STEALER, ACCESSIBILITY_ABUSE, DEVICE_ADMIN, DYNAMIC_DEX_LOADING, ROOT_EXPLOIT_SIGNALS, CRYPTO_RANSOMWARE |
| High | 6 pts | IMEI_EXFILTRATION, CONTACT_HARVESTING, KEYLOGGER_SIGNALS, AUDIO_RECORDING, SCREEN_OVERLAY, FIREBASE_C2, SELF_INSTALL_PACKAGES, CALL_INTERCEPTION, DATA_EXFILTRATION |
| Medium | 3 pts | LOCATION_TRACKING |

### A.3 Composite Finding Tiers

| Tier | Meaning | Point Value |
|------|---------|-------------|
| **Strong Static Correlation** | 3+ indicators matched | 20 pts |
| **Suspicious Activity** | 2 indicators matched | 10 pts |
| **Weak Indicator** | 1 indicator matched | 3 pts |
| **Observation** | 0 indicators matched | 0 pts |

---

## Appendix B: Example Analysis Output

### B.1 Sample Threat Score JSON

```json
{
  "risk_score": 73,
  "risk_level": "High Risk",
  "confidence": 80,
  "breakdown": {
    "Permissions": 9,
    "APIs": 20,
    "YARA": 20,
    "Network Indicators": 9,
    "Dynamic Loading": 0,
    "Certificate": 0
  },
  "reasons": [
    "Unexpected high-risk permission: BIND_ACCESSIBILITY_SERVICE",
    "Accessibility service abuse pattern detected",
    "External network indicators present in suspicious context"
  ],
  "analyst_notes": [
    "Expected capability: permission CAMERA matches declared category Media"
  ],
  "risk_contributors": [
    "Unexpected high-risk permission: BIND_ACCESSIBILITY_SERVICE",
    "Accessibility service abuse pattern",
    "External Network Sockets"
  ],
  "observed_frameworks": ["okhttp3", "firebase", "androidx"],
  "observed_capabilities": [
    "Camera Access",
    "Contacts Access",
    "Background Service Execution",
    "System Command Execution"
  ]
}
```

---

## Appendix C: Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     MALWARE WHISPERER                            │
│                   Android Malware Analysis Platform               │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────────┐
│   React Frontend     │
│   (TypeScript)       │
│                      │
│  - Upload Page       │
│  - Analysis Page     │
│  - Deception Page    │
│  - Sandbox Page      │
│  - Reports Page      │
└──────────┬───────────┘
           │ HTTP/REST + WebSocket
           │
┌──────────▼───────────────────────────────────────────────────────┐
│                    FastAPI Backend                                │
│                    (Python 3.12)                                  │
│                                                                   │
│  ┌──────────────────┐  ┌──────────────────┐  ┌────────────────┐ │
│  │ Security Layer   │  │  Auth Middleware │  │  Rate Limiter  │ │
│  │ - CSRF           │  │  - JWT           │  │  - 5/min login │ │
│  │ - CORS           │  │  - Cookies       │  │                │ │
│  │ - Headers        │  │  - HMAC Audit    │  │                │ │
│  └──────────────────┘  └──────────────────┘  └────────────────┘ │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │              Static Analysis Engine                         │  │
│  │                                                             │  │
│  │  Androguard ──┬──> Permissions      ──┐                    │  │
│  │               ├──> Certificate Info  ──┤                    │  │
│  │               ├──> Components        ──┤                    │  │
│  │               └──> Native Libraries  ──┤                    │  │
│  │                                         │                    │  │
│  │  DEX Bytecode ─┬──> IOC Extraction ────┤                    │  │
│  │                ├──> API Detection   ────┤──> Threat Score   │  │
│  │                └──> Framework Detect ───┤    (0-100)        │  │
│  │                                         │                    │  │
│  │  YARA Engine ──┬──> 16 Rules        ────┤                    │  │
│  │                └──> Pattern Match   ────┘                    │  │
│  │                                                             │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │          Dynamic Analysis (Sandbox)                         │  │
│  │                                                             │  │
│  │  Android Emulator (AVD)                                     │  │
│  │    │                                                        │  │
│  │    ├──> Frida Instrumentation ──> API Hooking              │  │
│  │    ├──> DNS Sinkhole ───────────> Query Logging            │  │
│  │    ├──> Firewall (iptables) ────> Egress Blocking          │  │
│  │    └──> ADB Bridge ──────────────> App Control             │  │
│  │                                                             │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │              Deception Layer (C2 Honeypot)                  │  │
│  │                                                             │  │
│  │  Fake C2 Server ───┬──> HTTP/HTTPS Endpoints               │  │
│  │                    ├──> Beacon Logging                      │  │
│  │                    └──> HMAC Audit Trail                    │  │
│  │                                                             │  │
│  │  DNS Sinkhole ─────┬──> UDP/53 Server                       │  │
│  │                    └──> All Queries → 127.0.0.1             │  │
│  │                                                             │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │                   Storage Layer                             │  │
│  │                                                             │  │
│  │  SQLite DB ────────┬──> APK Metadata                        │  │
│  │                    ├──> Analysis Results                    │  │
│  │                    ├──> C2 Beacons                          │  │
│  │                    ├──> DNS Queries                         │  │
│  │                    └──> WS Tickets                          │  │
│  │                                                             │  │
│  │  DiskCache ────────┬──> Analysis Cache (SHA-256 keys)       │  │
│  │                    └──> Skip Re-analysis                    │  │
│  │                                                             │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                   │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │               Report Generation                             │  │
│  │                                                             │  │
│  │  PDF Report ───────> Forensic Analysis Document             │  │
│  │  AI Brief ─────────> Gemini-powered Summary                 │  │
│  │  JSON Export ──────> Machine-readable Data                  │  │
│  │                                                             │  │
│  └────────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────────┘

External Tools:
  - Androguard (APK parsing)
  - YARA (pattern matching)
  - Frida (runtime instrumentation)
  - ADB (Android Debug Bridge)
  - Bundletool (AAB conversion)
  - Apktool (optional smali decompilation)
```

---

## Document Information

**Version**: 1.0  
**Last Updated**: 2026-07-04  
**Status**: Complete  
**Prepared For**: Hackathon Judges & Technical Reviewers  

**Contact**: The Malware Whisperer Team  
**Project**: CID Hackathon 2026

---

**End of Document**
