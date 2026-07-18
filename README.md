# Hamrah — Campus Ride-Sharing App

**Hamrah** is a campus-focused ride-sharing platform (final-year project) that connects
passengers with verified student drivers. It has two parts in this single repository:

| Part | Stack | Location |
|------|-------|----------|
| **Backend** | Python · FastAPI · PostgreSQL · SQLAlchemy · Firebase · YOLO/DeepFace | `hamrah-backend-main/` |
| **Frontend** | Flutter (Dart) · Android/iOS/Web/Desktop · Firebase Cloud Messaging · WebRTC | `hamrah-frontend-main/` |

The Flutter app talks to the FastAPI backend over HTTP (Dio) and WebSockets. Firebase is
used for push notifications on both sides.

---

## Repository layout

```
hello/
├── hamrah-backend-main/      # FastAPI backend
│   ├── app/
│   │   ├── main.py           # FastAPI app, router registration, Firebase init, scheduler
│   │   ├── config.py         # Settings loaded from .env (pydantic-settings)
│   │   ├── database.py       # SQLAlchemy engine/session
│   │   ├── models.py         # ORM models
│   │   ├── schemas.py        # Pydantic request/response schemas
│   │   ├── oauth2.py         # JWT auth flow
│   │   ├── firebase.py       # firebase-admin helpers
│   │   ├── scheduler.py      # APScheduler (AI recommendation cron)
│   │   ├── routers/          # API route modules (see "Backend API" below)
│   │   ├── services/         # business logic (FCM, mail, location, recommendations…)
│   │   └── face_verification/# YOLO + DeepFace face matching
│   ├── alembic/              # DB migrations
│   ├── alembic.ini
│   ├── requirements.txt
│   ├── best.pt               # YOLO face-detection model (REQUIRED for face verification)
│   ├── firebase_key.json     # Firebase service account (SECRET — do not commit)
│   ├── students.csv          # Seed data for dsu_students
│   └── uploads/              # uploaded images (created at runtime)
│
└── hamrah-frontend-main/     # Flutter app
    ├── lib/
    │   ├── main.dart
    │   ├── config/api_config.dart   # base URL + endpoint constants + Dio setup
    │   ├── screens/                 # UI screens (login, signup, ride booking, chat, calls…)
    │   ├── services/                # API client, auth, chat, location, FCM, session…
    │   └── widgets/                # reusable widgets (maps, location picker, alerts)
    ├── android/ ios/ web/ linux/ macos/ windows/
    ├── assets/                     # images + ringtone.mp3
    └── pubspec.yaml
```

---

## Features

### Authentication & Users
- JWT login with DSU Registration ID + password
- Passenger and driver signup with **OTP verification** (email)
- Forgot-password / reset-password flow via OTP
- Face verification at signup (CNIC image + live webcam capture)

### Rides
- Drivers post rides and manage their own rides
- Passengers search rides, request/book rides, view ride history
- Ride request accept/reject by driver
- AI-powered ride recommendations (scheduled daily via APScheduler)

### Real-time
- Live driver location tracking (WebSocket)
- In-app chat (WebSocket)
- In-app audio/video calls (WebRTC / Agora)
- Push notifications (Firebase Cloud Messaging)

### Safety
- SOS contacts (police, campus security, Hamrah support)
- Driver license OCR verification
- Two-way ratings & reviews (passenger ↔ driver)

---

## Backend (`hamrah-backend-main/`)

### Prerequisites
- **Python 3.10+**
- **PostgreSQL** (local or remote). A SQLite fallback exists for testing
  (`use_sqlite` in `app/config.py` → `hamrah_test.db`).
- A webcam (only for the live face-capture endpoint).
- `best.pt` YOLO model file placed in the backend root (required for face verification).

### Setup (Windows PowerShell)
```powershell
cd hamrah-backend-main
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Configure `.env`
Create `hamrah-backend-main/.env` (loaded by `app/config.py` via pydantic-settings):

```env
# Postgres
DATABASE_HOSTNAME=localhost
DATABASE_PORT=5432
DATABASE_NAME=fyp
DATABASE_USERNAME=postgres
DATABASE_PASSWORD=your_password

# JWT
SECRET_KEY=change_me_to_a_long_random_string
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Email (OTP / forgot password)
EMAIL_HOST=smtp.your-provider.com
EMAIL_PORT=587
EMAIL_USER=your@email.com
EMAIL_PASS=your_email_password

# Agora (calls)
AGORA_APP_ID=your_agora_app_id
AGORA_APP_CERTIFICATE=your_agora_certificate

# SOS
SOS_POLICE_NUMBER=15
SOS_HAMRAH_SUPPORT_NUMBER=+92...
SOS_CAMPUS_SECURITY_NUMBER=+92...

# AI recommendations (optional)
AI_PROVIDER=openai
AI_API_KEY=
AI_MODEL=gpt-4o-mini
AI_ENABLED=false
AI_RECOMMENDATION_HOUR=22
AI_RECOMMENDATION_MINUTE=0
```

> ⚠️ `firebase_key.json` and `.env` contain secrets — keep them private. They are ignored by `.gitignore`.

### Database
- Tables are auto-created on startup (`models.Base.metadata.create_all`).
- **Signup requires the `dsu_students` table to be populated.** Import `students.csv`
  via Postgres `COPY` (see `hamrah-backend-main/README.md` for the exact command), or use
  the seed scripts: `seed_data.py`, `seed_sqlite.py`, `seed_recommendation_test_data.py`.
- Migrations are managed with Alembic (`alembic/`, `alembic.ini`).

### Run the API
```powershell
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`
- Uploaded files served at: `http://127.0.0.1:8000/uploads/`

### Backend API (route groups)
| Prefix / path | Module | Purpose |
|---------------|--------|---------|
| `/login` | `routers/auth.py` | JWT login |
| `/users` | `routers/user.py` | Passenger/driver signup, OTP, me |
| `/password` | `routers/forgot_password.py` | Forgot/reset password |
| `/face-verification` | `routers/faceVerification.py` | CNIC + live face match |
| `/license` | `routers/license_ocr.py` | Driver license OCR |
| `/rides` | `routers/rides.py` | Post/list/active rides |
| `/ride_requests` | `routers/ride_request.py` | Search, book, accept/reject, history |
| `/ride_requests/search` | `routers/ride_request.py` | AI ride recommendations |
| `/recommendations` | `routers/recommendations.py` | Run recommendation engine |
| `/location` | `routers/location.py` | Live location WebSocket |
| `/chat` | `routers/chat.py` | In-ride chat (WebSocket) |
| `/calls` | `routers/calls.py` | WebRTC/Agora call signaling |
| `/ratings` | `routers/ratings.py` | Ratings & reviews |
| `/vehicles` | `routers/vehicles.py` | Vehicle listing/registration |
| `/drivers` | `routers/drivers.py` | Driver profile/registration |
| `/upload` | `routers/upload.py` | Image upload |
| `/sos` | `routers/sos.py` | SOS contacts |
| `/save-token` | `routers/notifications.py` | FCM device token |
| `/uploads/*` | static | Uploaded files |

### Face verification
- **YOLO** (`ultralytics`, `best.pt`) extracts faces.
- **DeepFace (ArcFace)** compares the CNIC photo to the live capture.
- `best.pt` is searched for at `best.pt`, `Main/best.pt`, `beta-testing/best.pt`.
  Missing it raises `FileNotFoundError("YOLO model (best.pt) not found")`.
- The live-capture endpoint opens the webcam — needs a GUI-capable machine.

---

## Frontend (`hamrah-frontend-main/`)

### Prerequisites
- **Flutter 3.x** (Dart SDK `^3.9.0`, see `pubspec.yaml`)
- A device/emulator, or a browser for web builds
- Firebase project configured (see `lib/firebase_options.dart`)

### Setup
```bash
cd hamrah-frontend-main
flutter pub get
```

### Configure the backend URL
The app points to the backend via `lib/config/api_config.dart`:
```dart
static const String baseUrl = String.fromEnvironment(
  'API_BASE_URL',
  defaultValue: 'http://192.168.0.105:8000',
);
```
Either edit the default, or pass it at build/run time:
```bash
flutter run --dart-define=API_BASE_URL=http://<your-backend-host>:8000
```
> Use your machine's LAN IP (not `localhost`) when running on a physical device.

### Run
```bash
flutter run                 # auto-detects target
flutter run -d chrome       # web
flutter run -d windows      # desktop
```

### Build
```bash
flutter build apk          # Android
flutter build ios          # iOS
flutter build web          # Web
flutter build windows      # Windows
```

### Frontend structure
- `lib/config/api_config.dart` — endpoint constants, Dio factory, 401 → login redirect.
- `lib/services/` — `api_client`, `auth_service`, `chat_service`, `ride_services`,
  `location_service`, `firebase_notification_service`, `UserSession` (token/role storage).
- `lib/screens/` — login, signup (passenger/driver), OTP, face verification, ride booking,
  ride history, driver dashboard, driver earnings, chat, call, ratings, notifications, SOS.
- `lib/widgets/` — OSM live-tracking map, location picker/autocomplete, alerts.

### Key dependencies
`dio`, `http`, `flutter_map` + `latlong2` (OSM maps), `geolocator`, `image_picker`,
`google_mlkit_text_recognition` (OCR), `flutter_webrtc` (calls), `web_socket_channel`,
`firebase_core` + `firebase_messaging`, `flutter_local_notifications`, `audioplayers`,
`share_plus`, `url_launcher`.

---

## Running the whole stack locally

1. **Start Postgres**, create the `fyp` database, seed `dsu_students`.
2. Configure `hamrah-backend-main/.env` and drop `best.pt` + `firebase_key.json` in the backend root.
3. Start the backend:
   ```powershell
   cd hamrah-backend-main
   .\venv\Scripts\Activate.ps1
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```
4. In another terminal, run the Flutter app pointed at the backend:
   ```bash
   cd hamrah-frontend-main
   flutter run --dart-define=API_BASE_URL=http://<your-LAN-IP>:8000
   ```
5. Sign up as a passenger and/or driver (face verification + OTP), then book/post rides.

---

## Notes & troubleshooting
- **Signup fails with "Invalid DSU Registration ID"** → `dsu_students` table is empty; seed it.
- **Face verification fails** → ensure `best.pt` exists in the backend root and the image
  has a clear front-facing face. The webcam endpoint won't work on a headless server.
- **App can't reach backend** → use the machine's LAN IP in `API_BASE_URL`, not `localhost`,
  and make sure the backend is bound to `0.0.0.0` (or the LAN interface) and the port is open.
- **Firebase init fails in the app** → check `lib/firebase_options.dart` and the Firebase
  project config; the app catches and prints the error but notifications won't work without it.
- **401 "session_expired"** → the Dio interceptor clears the session and returns the user to login.

---

## License
Final-year academic project. All rights reserved by the project authors.