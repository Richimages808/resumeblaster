# Talent Booking SaaS Platform

A production-ready SaaS platform connecting creative talent (models, photographers, stylists, etc.) with clients for professional photoshoots.

## 🚀 Features

- **Firebase Integration**: Authentication, Firestore database, and Cloud Storage
- **Role-Based Access Control**: Talent, Client, Admin, and Super Admin roles
- **Automated Verification**: Stripe Identity for client verification
- **Escrow Payments**: Secure payment processing with configurable terms
- **15% Platform Fee**: Automated fee collection via Stripe Connect
- **Comprehensive Talent Categories**: 15+ professional photoshoot roles
- **Admin Portal**: User management, dispute resolution, and analytics

## 📋 Tech Stack

- **Backend**: Python 3.10+ with Flask
- **Database**: Firebase Firestore (NoSQL)
- **Authentication**: Firebase Auth with JWT
- **Payments**: Stripe Connect
- **Storage**: Firebase Storage
- **Email**: SendGrid

## 🛠️ Installation

### Prerequisites

- Python 3.10 or higher
- Firebase project with Firestore and Storage enabled
- Stripe account
- SendGrid account (for emails)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd talent-booking-saas
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your credentials:
   - Firebase project ID and service account path
   - Stripe API keys
   - SendGrid API key

5. **Add Firebase service account key**
   - Download your Firebase service account JSON from Firebase Console
   - Place it at `./firebase/service-account-key.json`

## 🏃 Running the Application

```bash
python backend/main.py
```

The API will be available at `http://localhost:5000`

## 📚 API Documentation

### Authentication

All protected endpoints require a Firebase ID token in the Authorization header:

```
Authorization: Bearer <firebase-id-token>
```

### Base URL

```
http://localhost:5000/api/v1
```

### Key Endpoints

- `POST /auth/signup` - Create new user account
- `GET /users/me` - Get current user profile
- `POST /talent/apply` - Apply to become talent
- `POST /bookings` - Create new booking (clients only)
- `GET /admin/users` - List all users (admins only)

See `docs/api_documentation.md` for complete API reference.

## 🔒 Security

- JWT token verification on all protected routes
- Role-based access control (RBAC)
- Rate limiting (100 req/min for users, 1000 req/min for admins)
- Firestore security rules
- HTTPS required in production

## 📁 Project Structure

```
talent-booking-saas/
├── backend/
│   ├── core/              # Core functionality
│   ├── middleware/        # Request/response middleware
│   ├── services/          # Business logic
│   ├── api/               # API routes
│   └── config.py          # Configuration
├── firebase/              # Firebase configuration
├── docs/                  # Documentation
└── requirements.txt       # Python dependencies
```

## 🧪 Testing

```bash
pytest
```

## 📝 License

[Your License Here]

## 👥 Contributing

[Contributing guidelines]

## 📧 Support

For support, email support@yourplatform.com
