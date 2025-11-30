# Quick Setup Guide

## 🚀 Quick Start (5 minutes)

### Step 1: Configure Environment Variables

Run the setup script:
```bash
cd "D:/Antigravity Repository"
python setup_env.py
```

**You'll be prompted for:**
1. **Firebase Project ID** - Get from Firebase Console
2. **Stripe Secret Key** - Get from https://dashboard.stripe.com/apikeys
   - Your publishable key is already configured: `pk_live_G5O7cnOmSWA6hJwLrAQ4V5oC`
   - You need to add the **SECRET key** (starts with `sk_live_...`)
3. **SendGrid API Key** - Get from SendGrid Dashboard
4. **From Email** - Your verified sender email

### Step 2: Download Firebase Service Account

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Select your project
3. Click ⚙️ Settings → Project Settings
4. Go to **Service Accounts** tab
5. Click **"Generate new private key"**
6. Save the downloaded JSON file to:
   ```
   D:/Antigravity Repository/firebase/service-account-key.json
   ```

### Step 3: Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate it
venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### Step 4: Run the Application

```bash
python backend/main.py
```

**Expected output:**
```
INFO - Firebase Admin SDK initialized
INFO - Middleware registered
INFO - All blueprints registered
 * Running on http://0.0.0.0:5000
```

### Step 5: Test the API

Open browser: http://localhost:5000

You should see:
```json
{
  "message": "Talent Booking SaaS API",
  "version": "1.0.0",
  "endpoints": { ... }
}
```

---

## 🔑 Getting Your Stripe Secret Key

1. **Log in to Stripe:** https://dashboard.stripe.com/
2. Go to **Developers** → **API keys**
3. You'll see two keys:
   - ✅ **Publishable key:** `pk_live_G5O7cnOmSWA6hJwLrAQ4V5oC` (already have)
   - 🔒 **Secret key:** Click **"Reveal live key"** to copy

**IMPORTANT:** 
- The secret key starts with `sk_live_...`
- Never share it publicly
- Keep it secure in your `.env` file

---

## ⚠️ Production vs Test Mode

You're using **LIVE** keys (`pk_live_...`). This means:
- ✅ Real payments will be processed
- ✅ Real money will be transferred
- ⚠️ Use carefully during development

**Recommended for testing:**
1. Switch Stripe Dashboard to **Test mode** (toggle in top-right)
2. Use test keys instead:
   - `pk_test_...` (publishable)
   - `sk_test_...` (secret)
3. Test the entire flow with fake cards
4. Switch to live keys when ready for production

---

## 📞 Need Help?

If you encounter any issues:
1. Check the [Deployment Guide](file:///C:/Users/Rich/.gemini/antigravity/brain/934fcd6b-1ece-4edc-8b9d-fdbee180380d/deployment_guide.md)
2. Review the troubleshooting section
3. Verify all credentials are correct

---

## ✅ Setup Checklist

- [ ] Run `setup_env.py` and enter all credentials
- [ ] Download Firebase service account key
- [ ] Save service account to `./firebase/service-account-key.json`
- [ ] Install dependencies with `pip install -r requirements.txt`
- [ ] Run `python backend/main.py`
- [ ] Test API at http://localhost:5000
- [ ] Create first admin user
- [ ] Set up Firestore security rules (see deployment guide)
