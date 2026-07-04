# Deception Flow Diagnosis

## What Triggers Events to Display on Live Deception Page

### 🔍 **CRITICAL REQUIREMENT: APK Must Have IOCs**

The deception events will ONLY appear if:

1. **The APK contains IOCs (URLs, IPs, or Domains)**
   - IOCs are extracted during static analysis from:
     - DEX bytecode
     - AndroidManifest.xml
     - Native libraries (.so files in lib/arm64-v8a/)
     - Smali strings (if apktool is available)

2. **IOCs must pass validation filters**:
   - **Domains**: Must have valid TLD, not localhost/example/test/invalid
   - **IPs**: Must be valid IPv4, not 127.0.0.1/localhost/0.0.0.0/255.255.255.255
   - **URLs**: Must have valid hostname

### 📝 **Step-by-Step Flow**

#### **STEP 1: Upload APK**
```
User uploads APK → Backend analyzes → Extracts IOCs
```

**What's extracted:**
- `analysis.py:_extract_iocs()` scans bytecode for:
  - URL patterns: `http://` or `https://` followed by domain
  - IP patterns: IPv4 addresses
  - Domain patterns: `domain.tld` format

**Validation happens here** - many strings get filtered out!

#### **STEP 2: Check IOCs in Response**
```json
{
  "iocs": {
    "urls": ["http://example-c2.com/api"],
    "ips": ["192.168.1.100"],
    "domains": ["malware-c2.com", "example-c2.com"]
  }
}
```

**If this is EMPTY, nothing will display!**

#### **STEP 3: Auto-Seed IOCs**
```typescript
// ApkUpload.tsx line 67
const hasIocs = (result.iocs?.urls?.length || 0) + 
                (result.iocs?.ips?.length || 0) + 
                (result.iocs?.domains?.length || 0) > 0

if (hasIocs) {
  api.seedIocsToDeception(result.sha256)
}
```

**This only runs if IOCs exist!**

#### **STEP 4: Backend Seeds Events**
```python
# main.py line 1764
@app.post("/api/deception/seed-iocs/{sha256}")
```

Creates C2 events for:
- Up to 30 domains → DNS targets + C2 events
- Up to 20 IPs → C2 events  
- Up to 20 URLs → C2 events

Each event has:
- `source='live'`
- `case_id=sha256`
- `classification='static_ioc_intelligence'`

#### **STEP 5: Deception Page Loads Events**
```typescript
// DeceptionPage.tsx line 56
useEffect(() => {
  api.listC2Events(200, caseId).then(events => {
    setHistoricalEvents(events.filter(e => e.source === 'live'))
  })
}, [currentApk, caseId])
```

Filters events by `case_id` (which equals APK sha256)

---

## 🚨 **Why Nothing Displays - Common Issues**

### **Issue 1: APK Has NO Valid IOCs**
**Symptom:** Upload succeeds, but deception page shows "Awaiting Intelligence"

**Cause:** 
- APK doesn't contain hardcoded URLs/IPs/domains
- All extracted strings were filtered out as invalid (localhost, example.com, etc.)

**Solution:** Test with an APK that has real network IOCs

### **Issue 2: IOCs Were Filtered Out**
**Symptom:** You see strings in the code but they're not in `iocs` field

**Cause:** Validation filters removed them:
```python
# analysis.py - These get REJECTED:
- localhost, example.com, test.com, invalid
- 127.0.0.1, 0.0.0.0, 255.255.255.255
- Domains without valid TLD
- IPs in file paths (e.g., "/192/config")
```

**Solution:** Use APKs with real C2 infrastructure domains

### **Issue 3: Seed Endpoint Failed Silently**
**Symptom:** IOCs exist but no events created

**Cause:** 
```typescript
// ApkUpload.tsx line 69 - silent failure
api.seedIocsToDeception(result.sha256).catch(() => {
  // Non-critical — silent failure is fine
})
```

**Solution:** Check browser DevTools console for errors

### **Issue 4: Database Not Initialized**
**Symptom:** Backend error when seeding

**Cause:** SQLite database tables don't exist yet

**Solution:** Backend should auto-create tables on startup

---

## ✅ **How to Test Properly**

### **Test 1: Check if IOCs were extracted**
After upload, look at the response in browser DevTools:

```javascript
// Network tab → /api/upload response
{
  "iocs": {
    "urls": [],     // ← Should have entries!
    "ips": [],      // ← Should have entries!
    "domains": []   // ← Should have entries!
  }
}
```

### **Test 2: Check if seeding happened**
Browser console should show:
```
POST http://localhost:8000/api/deception/seed-iocs/abc123... 
Status: 200
Response: {"status": "success", "seeded": 15, "message": "..."}
```

### **Test 3: Check if events exist in DB**
```bash
# Run in backend directory
python -c "
import sqlite3
conn = sqlite3.connect('apks.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*) FROM c2_events WHERE source=\"live\"')
print(f'Total events: {cursor.fetchone()[0]}')
cursor.execute('SELECT case_id, classification, path FROM c2_events LIMIT 5')
for row in cursor.fetchall():
    print(f'{row[0][:16]}... | {row[1]} | {row[2]}')
conn.close()
"
```

### **Test 4: Check frontend state**
React DevTools → AppState:
```javascript
currentApk: {
  sha256: "abc123...",  // ← Should match case_id in events
  iocs: {
    urls: [...],        // ← Should have data
    domains: [...]      // ← Should have data
  }
}
```

---

## 🎯 **What You Should See**

**If IOCs exist and seeding worked:**

1. **Stats Panel:**
   - Total C2 Events: 15+ (number of IOCs seeded)
   - DNS Hits: 0 (no real DNS traffic yet)

2. **DNS Divert Log:**
   - Lists extracted domains
   - Each shows: `domain.com → deception-target`

3. **C2 Connections Panel:**
   - Shows IPs/domains as connection targets
   - Status: "Intelligence Target"

4. **Command Capture Panel:**
   - Shows each IOC as a captured command
   - Type: "IOC"
   - Description: "IOC extracted from static analysis — deception target identified."

5. **Deception Flow Diagram:**
   - Shows "Active" with event count

---

## 💡 **Quick Fix: Add Debug Logging**

### Frontend (ApkUpload.tsx line 67):
```typescript
const hasIocs = (result.iocs?.urls?.length || 0) + 
                (result.iocs?.ips?.length || 0) + 
                (result.iocs?.domains?.length || 0) > 0

console.log('🔍 IOC Check:', {
  hasIocs,
  urls: result.iocs?.urls?.length || 0,
  ips: result.iocs?.ips?.length || 0,
  domains: result.iocs?.domains?.length || 0
})

if (hasIocs) {
  console.log('🌱 Seeding IOCs to deception...')
  api.seedIocsToDeception(result.sha256)
    .then(res => console.log('✅ Seeding result:', res))
    .catch(err => console.error('❌ Seeding failed:', err))
}
```

### Backend (main.py line 1810):
```python
logger.info(f"🌱 Seeding IOCs for {sha256}: {len(domains)} domains, {len(ips)} IPs, {len(urls)} URLs")
# ... after seeding ...
logger.info(f"✅ Seeded {seeded} IOCs to deception pipeline")
```

---

## 🔧 **Most Likely Issue**

**Your test APK probably has NO valid IOCs!**

Many sample/test APKs don't have hardcoded network endpoints. Try:
1. A real app that connects to a server
2. A malware sample (use caution!)
3. An APK with hardcoded API endpoints

**To verify:** Check the upload response `iocs` field in browser DevTools Network tab.
