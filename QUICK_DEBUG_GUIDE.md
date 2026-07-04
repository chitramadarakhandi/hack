# Quick Debug Guide - Live Deception Not Showing Events

## 🚀 **Start Here**

### 1. Upload an APK

### 2. Open Browser Console (F12)

### 3. Look for these messages:

#### ✅ **Good - IOCs Found:**
```
🔍 IOC Detection Check: {hasIocs: true, urls: 3, ips: 1, domains: 5, totalIOCs: 9}
🌱 Seeding IOCs to deception pipeline...
✅ Seeding result: {status: "ok", seeded: 9, message: "Seeded 9 IOC intelligence events into deception pipeline."}
```
→ **Navigate to Deception page - you should see 9 events**

#### ❌ **Problem - No IOCs:**
```
🔍 IOC Detection Check: {hasIocs: false, urls: 0, ips: 0, domains: 0, totalIOCs: 0}
⚠️ No IOCs found in APK - Deception page will show no static intelligence.
💡 The APK needs hardcoded URLs, IPs, or domains to populate the deception view.
```
→ **Your APK has no network IOCs - try a different APK**

---

## 🔍 **Root Cause**

**90% of the time:** Your test APK doesn't have hardcoded URLs, IPs, or domains in its code.

**10% of the time:** 
- Backend seeding endpoint failed (check backend logs)
- Database not initialized
- case_id mismatch

---

## 📝 **Backend Logs to Check**

Start your backend and watch for:

```bash
# Good
🌱 Seeding IOCs for APK abc123... | Package: com.example.app | Domains: 5, IPs: 1, URLs: 3
✅ Seeded 9 IOC events to deception pipeline for abc123...

# Bad
⚠️ No IOCs found for abc123... - Deception intelligence will be empty
```

---

## 🧪 **Quick Test**

### Check the Upload Response:

**Browser DevTools → Network Tab → `/api/upload` → Response:**

```json
{
  "iocs": {
    "urls": [],      // ← Empty = No events will show
    "ips": [],       // ← Empty = No events will show
    "domains": []    // ← Empty = No events will show
  }
}
```

**If all empty, the APK has no IOCs!**

---

## ✅ **What to Try**

1. **Use a real production APK** (social media, banking, weather app)
2. **Check if APK has network code:**
   - Open in Android Studio APK Analyzer
   - Search for `http://` or `https://`
   - Look for API endpoint strings

3. **Create a test APK with hardcoded URLs:**
   ```java
   String API_URL = "https://test-server.com/api";
   String BACKUP = "192.168.1.100";
   ```

---

## 🎯 **Expected Behavior**

### **With IOCs:**
- Browser console shows seeding success
- Deception page shows events immediately
- DNS Divert Log shows domains
- C2 Connections shows targets
- Command Capture shows IOC events

### **Without IOCs:**
- Browser console warns "No IOCs found"
- Deception page shows "Awaiting Intelligence" message
- All panels are empty

---

## 💡 **TL;DR**

**The deception events are triggered by IOCs (URLs/IPs/domains) extracted from your APK's bytecode.**

**If your APK has no network endpoints in its code, nothing will display.**

**Check browser console logs after upload to see if IOCs were found!**
