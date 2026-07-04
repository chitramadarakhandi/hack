# What Exactly Triggers Events on Live Deception Page

## 🎯 **The Answer: IOCs Must Exist in Your APK**

When you upload an APK and nothing shows on the Deception page, it's because:

**Your APK has NO network IOCs (URLs, IP addresses, or domains) embedded in its code.**

---

## 🔍 **What Gets Extracted as IOCs**

During static analysis, the backend scans:

1. **DEX bytecode** (compiled Java/Kotlin code)
2. **AndroidManifest.xml**
3. **Native libraries** (.so files)
4. **Smali strings** (if apktool is available)

Looking for:
- **URLs**: `http://example.com/api` or `https://c2-server.net/endpoint`
- **IP Addresses**: `192.168.1.100`, `10.0.0.5`, `8.8.8.8`
- **Domains**: `malware-c2.com`, `api.evil-server.net`

---

## ❌ **What Gets FILTERED OUT**

These patterns are **rejected** and won't create deception events:

### Rejected Domains:
- `localhost`, `example.com`, `example.org`, `test.com`
- `invalid`, `local`, `localdomain`
- Domains without valid TLDs
- Single-word domains (e.g., `myserver`)

### Rejected IPs:
- `127.0.0.1` (localhost)
- `0.0.0.0` (any address)
- `255.255.255.255` (broadcast)
- Private ranges in file paths (e.g., `/data/192/config`)

### Rejected URLs:
- `file://` URLs
- URLs with invalid hostnames
- URLs embedded in resource paths

---

## ✅ **Exact Trigger Flow**

### **Step 1: Upload APK**
```
POST /api/upload
↓
Backend runs static analysis
↓
Extracts IOCs using regex patterns
↓
Filters out invalid/test domains
↓
Returns analysis with iocs field
```

### **Step 2: Frontend Checks IOCs**
```typescript
// ApkUpload.tsx (NOW WITH DEBUG LOGS)
const hasIocs = (result.iocs?.urls?.length || 0) + 
                (result.iocs?.ips?.length || 0) + 
                (result.iocs?.domains?.length || 0) > 0

console.log('🔍 IOC Detection Check:', {
  hasIocs,
  urls: result.iocs?.urls?.length || 0,
  ips: result.iocs?.ips?.length || 0,
  domains: result.iocs?.domains?.length || 0
})
```

**Check your browser console for this log!**

### **Step 3: Auto-Seed (Only if IOCs exist)**
```typescript
if (hasIocs) {
  console.log('🌱 Seeding IOCs to deception pipeline...')
  api.seedIocsToDeception(result.sha256)
    .then(res => console.log('✅ Seeding result:', res))
    .catch(err => console.error('❌ Seeding failed:', err))
} else {
  console.warn('⚠️ No IOCs found in APK')
}
```

**If no IOCs, seeding is SKIPPED!**

### **Step 4: Backend Creates Events**
```python
# main.py (NOW WITH DEBUG LOGS)
logging.info(f"🌱 Seeding IOCs for APK {sha256[:16]}...")

# Creates C2 events for each IOC:
# - Up to 30 domains
# - Up to 20 IPs
# - Up to 20 URLs

logging.info(f"✅ Seeded {seeded} IOC events to deception pipeline")
```

**Check your backend logs for these messages!**

### **Step 5: Deception Page Loads Events**
```typescript
// DeceptionPage.tsx
useEffect(() => {
  api.listC2Events(200, caseId).then(events => {
    setHistoricalEvents(events.filter(e => e.source === 'live'))
  })
}, [currentApk, caseId])
```

Filters by `case_id` = APK's sha256 hash

---

## 🐛 **How to Debug**

### **1. Open Browser Console (F12)**

After uploading an APK, you should see:

**If IOCs exist:**
```
🔍 IOC Detection Check: {hasIocs: true, urls: 5, ips: 2, domains: 8, totalIOCs: 15}
🌱 Seeding IOCs to deception pipeline...
✅ Seeding result: {status: "ok", seeded: 15, message: "..."}
```

**If NO IOCs:**
```
🔍 IOC Detection Check: {hasIocs: false, urls: 0, ips: 0, domains: 0, totalIOCs: 0}
⚠️ No IOCs found in APK - Deception page will show no static intelligence.
💡 The APK needs hardcoded URLs, IPs, or domains to populate the deception view.
```

### **2. Check Network Tab**

Look at the `/api/upload` response:

```json
{
  "sha256": "abc123...",
  "iocs": {
    "urls": ["http://api.example-server.com"],  // ← Should have entries
    "ips": ["192.168.1.100"],                    // ← Should have entries
    "domains": ["c2-server.net", "api.evil.com"] // ← Should have entries
  }
}
```

**If all three arrays are empty `[]`, nothing will display!**

### **3. Check Backend Logs**

Run the backend and watch for:

```
🌱 Seeding IOCs for APK abc123... | Package: com.example.app | Domains: 8, IPs: 2, URLs: 5
✅ Seeded 15 IOC events to deception pipeline for abc123...
```

**Or:**
```
⚠️ No IOCs found for abc123... - Deception intelligence will be empty
```

---

## 🧪 **How to Test with a Real Example**

### **Option 1: Use an APK with Known IOCs**

Most production apps have API endpoints. For example:
- Social media apps: `https://api.facebook.com`
- Weather apps: `https://api.openweathermap.org`
- Banking apps: `https://api.bank-name.com`

### **Option 2: Create a Test APK**

Create a simple Android app with hardcoded URLs:

```java
// MainActivity.java
public class MainActivity extends AppCompatActivity {
    private static final String API_URL = "https://test-c2-server.com/api";
    private static final String BACKUP_IP = "192.168.100.50";
    
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        // Your code here
    }
}
```

Build the APK and upload it. You should see:
- 1 URL: `https://test-c2-server.com/api`
- 1 IP: `192.168.100.50`
- 1 Domain: `test-c2-server.com`

### **Option 3: Check Existing APKs**

Open your APK in a tool like:
- **APK Analyzer** (Android Studio)
- **jadx-gui** (Java decompiler)
- **apktool** (decompile to smali)

Search for:
- `http://` or `https://`
- IP address patterns
- Domain names

If you don't find any, that APK won't have IOCs.

---

## 📊 **What You'll See on Deception Page**

### **When IOCs Exist:**

1. **Stats Panel:**
   ```
   Events/sec: 0.0
   Total C2 Events: 15        ← Number of IOCs seeded
   DNS Hits: 0
   Active Connections: 15     ← Shows IOC targets
   ```

2. **DNS Divert Log:**
   ```
   🌐 c2-server.net → deception-target     5 packets
   🌐 api.evil.com → deception-target      3 packets
   🌐 malware.com → deception-target       2 packets
   ```

3. **C2 Connections:**
   ```
   192.168.100.50:80    Intelligence Target    Medium
   c2-server.net:443    Intelligence Target    Medium
   ```

4. **Command Capture:**
   ```
   IOC  /dns/c2-server.net
   "IOC extracted from static analysis — deception target identified."
   ```

### **When NO IOCs:**

```
⚠️ Awaiting Deception Intelligence For This APK

No deception events have been captured yet. Events will appear here when:
(1) the sandbox runs and finds network indicators,
(2) real malware traffic hits the C2 honeypot at /c2/*,
or (3) DNS queries hit the sinkhole for domains found in this APK.
```

---

## 🎯 **Summary**

### **Events Trigger When:**

✅ APK contains valid URLs/IPs/domains  
✅ IOCs pass validation filters  
✅ Frontend calls `seedIocsToDeception()`  
✅ Backend creates C2 events with `source='live'` and `case_id=sha256`  
✅ Deception page loads events filtered by `case_id`

### **Events DON'T Trigger When:**

❌ APK has no hardcoded network indicators  
❌ All extracted strings were filtered out (localhost, example.com, etc.)  
❌ Seeding endpoint failed (check console/logs)  
❌ Wrong case_id/sha256 mismatch

---

## 💡 **Debug Checklist**

1. **Check browser console** for IOC detection logs
2. **Check Network tab** for `/api/upload` response → `iocs` field
3. **Check backend logs** for seeding messages
4. **Verify APK has real network endpoints** (not test/example domains)
5. **Try a different APK** that definitely makes network calls

**The most common issue: Test APKs simply don't have network IOCs!**
