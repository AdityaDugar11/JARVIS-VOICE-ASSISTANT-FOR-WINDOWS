# JARVIS Companion App — Android

> Control your PC JARVIS from your phone over WiFi/LAN.

## 📱 Features
- **Real-time chat** with JARVIS via WebSocket
- **Quick command chips** (Time, Battery, System, Music, etc.)
- **Dark Iron Man-inspired theme**
- **Connection settings** — configure IP + Port
- **Live status indicator** with pulse animation

## 🚀 Quick Test (Expo Go — No Build Required)

### Step 1: Install Expo Go on your phone
- Download **Expo Go** from Google Play Store

### Step 2: Start the dev server on PC
```bash
cd jarvis-mobile
set NODE_OPTIONS=--no-experimental-strip-types
npx expo start
```

### Step 3: Scan QR code
- Open Expo Go on your phone
- Scan the QR code shown in the terminal
- The app loads instantly on your phone!

### Step 4: Connect to JARVIS
- Make sure JARVIS is running on your PC (`python ui/dashboard.py`)
- In the companion app, tap ⚙️ Settings
- Enter your PC's IP address (shown in JARVIS terminal, e.g., `192.168.1.100`)
- Port: `8765`
- Tap Connect!

## 📦 Build APK (Standalone Android App)

### Option A: EAS Cloud Build (Easiest — Free)
1. Create a free account at https://expo.dev/signup
2. Login:
   ```bash
   set NODE_OPTIONS=--no-experimental-strip-types
   npx eas login
   ```
3. Build APK:
   ```bash
   npx eas build --platform android --profile preview
   ```
4. Download the `.apk` from the link Expo provides
5. Transfer to phone and install!

### Option B: Local Build (Requires Android Studio)
1. Install Android Studio + Android SDK
2. Set environment variables:
   ```bash
   set ANDROID_HOME=C:\Users\YOUR_NAME\AppData\Local\Android\Sdk
   ```
3. Generate native project:
   ```bash
   npx expo prebuild --platform android
   ```
4. Build APK:
   ```bash
   cd android
   gradlew.bat assembleRelease
   ```
5. APK will be at: `android/app/build/outputs/apk/release/app-release.apk`

## 🔧 Troubleshooting

### Node v24 TypeScript Error
If you get `ERR_UNSUPPORTED_NODE_MODULES_TYPE_STRIPPING`:
```bash
set NODE_OPTIONS=--no-experimental-strip-types
```

### Can't Connect to JARVIS?
1. Make sure both devices are on the same WiFi network
2. Check your PC IP: run `ipconfig` and look for IPv4 Address
3. Check Windows Firewall allows port 8765
4. Make sure JARVIS dashboard is running

### Find Your PC IP
```bash
ipconfig
```
Look for: `IPv4 Address . . . : 192.168.x.x`

## 📁 Project Structure
```
jarvis-mobile/
├── App.js          # Main React Native app
├── app.json        # Expo configuration
├── eas.json        # EAS build profiles
├── package.json    # Dependencies
└── assets/         # Icons and splash screen
```
