# ReFind — Intelligent Campus Lost & Found

**Find what matters. Recover what is yours.**

ReFind is an intelligent campus lost and found platform designed to help students report, identify and recover lost belongings through machine learning, ownership verification and private communication.

## Live Demo

- **Website:** https://re-find-alpha.vercel.app
- **Backend API:** https://refind-k9uo.onrender.com
- **API Documentation:** https://refind-k9uo.onrender.com/docs

## Problem Statement

Students frequently lose personal belongings on campus. Traditional lost and found systems rely on notice boards, messaging groups and manual searching.

These methods are inefficient, fragmented and lack proper ownership verification, making it difficult for students to recover their belongings.

## Proposed Solution

ReFind provides a centralized platform where students can report lost and found items, discover potential matches through intelligent search, verify ownership and communicate privately to arrange item recovery.

The platform combines machine learning, computer vision and contextual information to simplify the recovery process.

## Key Features

### Lost and Found Management

- Create lost and found reports.
- Upload item photographs.
- Specify item category, colour, location and date.
- Browse and filter reported items.
- Track report and recovery status.

### Intelligent Matching and Search

- Automatic matching between lost and found reports.
- Text-based item search.
- Image-based similarity search.
- Colour and contextual similarity.
- Duplicate report detection.
- Hybrid similarity ranking.

### Ownership Verification

- Submit ownership claims linked to original lost reports.
- Configure private verification questions.
- Review claimant's original lost post and photographs.
- Approve or reject ownership claims.
- Withdraw pending claims.
- Confirm successful item recovery.

### Communication

- Private messaging between authorized claim participants.
- Chat access after claim approval.
- Direct navigation between conversations and associated reports.
- Match, claim and message notifications.

### Administration

- Campus-wide lost and found statistics.
- User and report monitoring.
- Report moderation.
- Recovery rate analysis.
- Category and location statistics.
- Administrative audit logs.

### User Experience

- Simple and intuitive navigation.
- Responsive interface.
- Light, dim, dark and system appearance modes.
- Profile management.
- Notification preferences.

## Machine Learning Implementation

ReFind supports two operating modes to balance intelligent matching capabilities and deployment resource requirements.

### Full Mode

The advanced machine learning implementation includes:

| Technique | Purpose |
|---|---|
| CLIP | Image embeddings and text-to-image similarity |
| MiniLM | Semantic text embeddings |
| Cosine similarity | Embedding comparison |
| K-Means clustering | Dominant colour extraction |
| Perceptual hashing | Duplicate image detection |
| EasyOCR | Text extraction from photographs |
| YOLO | Object detection |
| Hybrid matching | Combined similarity ranking |

The hybrid matching engine combines available visual, textual and contextual evidence to identify potentially matching belongings.

### Lite Mode — Public Deployment

The publicly deployed application uses a lightweight implementation optimized for free cloud infrastructure.

Lite mode includes:

- Token-based text vector similarity.
- Perceptual image hashing.
- Colour extraction and comparison.
- Category similarity.
- Location and date comparison.
- Lightweight hybrid matching.
- Duplicate detection.

The original advanced ML implementation remains available in the repository. Lite mode avoids loading heavyweight deep learning models, reducing memory consumption and hosting requirements.

ReFind does not rely on external generative AI or LLM APIs.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | Tailwind CSS, Lucide React |
| Backend | Python, FastAPI, Uvicorn |
| Machine Learning | PyTorch, CLIP, Sentence Transformers, Scikit-learn |
| Computer Vision | Pillow, ImageHash, OpenCV, YOLO, EasyOCR |
| Database | PostgreSQL, Supabase, pgvector |
| Authentication | Supabase Auth |
| Image Storage | Supabase Storage |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    A[Students and Administrators] --> B[React Frontend - Vercel]
    B --> C[FastAPI Backend - Render]
    B --> G[Supabase Authentication]
    C --> D[Matching and Search Engine]
    C --> E[Supabase PostgreSQL]
    C --> G
    C --> H[Supabase Storage]
    D --> E
    E --> I[Reports and Item Features]
    E --> J[Claims and Messages]
    E --> K[Notifications and Audit Logs]
```

## Item Recovery Workflow

```mermaid
flowchart TD
    A[Report Lost Item] --> C[Intelligent Matching]
    B[Report Found Item] --> C
    C --> D[Discover Potential Match]
    D --> E[Submit Linked Ownership Claim]
    E --> F[Review Lost Post and Verification Answers]
    F --> G{Finder Decision}
    G -->|Approve| H[Private Communication]
    G -->|Reject| I[Claim Rejected]
    H --> J[Arrange Item Handover]
    J --> K[Confirm Recovery]
```

## Project Structure

```text
ReFind/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── ml/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   ├── requirements.txt
│   ├── requirements-lite.txt
│   └── .env.example
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── contexts/
│   │   ├── lib/
│   │   └── pages/
│   ├── package.json
│   └── vercel.json
├── .gitignore
└── README.md
```

## Local Installation and Setup

### Prerequisites

- Python 3.12 recommended for Lite mode.
- Node.js and npm.
- Git.
- Supabase project.

### 1. Clone the Repository

```bash
git clone https://github.com/PN88NP/ReFind.git
cd ReFind
```

### 2. Configure the Database

Create a Supabase project and configure:

- PostgreSQL database tables.
- pgvector extension.
- Supabase Authentication.
- Row-level security policies.
- Claim and messaging database functions.
- Private storage bucket named report-images.

A compatible database schema and SQL functions are required for the complete application to work. Database setup documentation and migration coverage may require further completion.

### 3. Backend Setup

```bash
cd backend

python3 -m venv .venv

source .venv/bin/activate

pip install -r requirements-lite.txt
```

Create a `.env` file in the backend directory using `.env.example` as a reference.

```env
APP_NAME=ReFind
APP_ENV=development
ML_MODE=lite

SUPABASE_URL=your_supabase_url
SUPABASE_PUBLISHABLE_KEY=your_publishable_key
SUPABASE_SECRET_KEY=your_secret_key

FRONTEND_URL=http://localhost:5173
```

Start the backend:

```bash
ML_MODE=lite python -m uvicorn app.main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

API documentation:

```text
http://localhost:8000/docs
```

For Full mode, install the additional machine learning dependencies listed in `requirements.txt` using a compatible Python and PyTorch environment.

### 4. Frontend Setup

Open another terminal from the project root:

```bash
cd frontend

npm install
```

Create a `.env.local` file:

```env
VITE_SUPABASE_URL=your_supabase_url
VITE_SUPABASE_PUBLISHABLE_KEY=your_publishable_key
VITE_API_URL=http://localhost:8000/api/v1
```

Start the frontend:

```bash
npm run dev
```

Open:

```text
http://localhost:5173
```

### 5. Production Build

```bash
npm run build
```

The production frontend files will be generated in the `dist` directory.

## API Overview

| Endpoint | Purpose |
|---|---|
| /api/v1/auth | Authentication and account information |
| /api/v1/reports | Lost and found reports |
| /api/v1/search | Intelligent item search |
| /api/v1/matches | Automatic matching results |
| /api/v1/claims | Ownership verification |
| /api/v1/messages | Private communication |
| /api/v1/notifications | User notifications |
| /api/v1/dashboard | Dashboard statistics |
| /api/v1/admin | Administrator operations |
| /api/v1/profile | Profile management |
| /api/v1/preferences | User preferences |
| /health | Application health |
| /health/database | Database connectivity |

Detailed API documentation is available through FastAPI Swagger UI.

## Security and Privacy

ReFind incorporates:

- Token-based authentication.
- Role-based access control.
- Protected backend endpoints.
- Private image storage with temporary signed URLs.
- Restricted ownership verification answers.
- Participant-based conversation access.
- Input validation.
- Administrative audit logging.

Backend secret keys must never be exposed in frontend configuration or committed to public repositories.

Email confirmation is temporarily disabled for the hackathon demonstration. Verified email ownership should be restored before real campus-wide deployment.

## Deployment

The public application is deployed using free cloud services.

| Service | Provider |
|---|---|
| Frontend | Vercel |
| Backend | Render |
| Database | Supabase |
| Authentication | Supabase Auth |
| Image Storage | Supabase Storage |
| Repository | GitHub |

The deployed application does not depend on a personal laptop remaining switched on.

## Known Limitations

- The public deployment uses Lite mode due to free hosting resource constraints.
- Lite mode provides reduced semantic and visual understanding compared with the full ML implementation.
- The backend may experience cold starts after periods of inactivity.
- Matching results indicate potential similarity and do not establish ownership.
- Ownership claims require manual approval.
- Some mobile browsers may experience compatibility issues.
- Additional database setup documentation, security testing and scalability testing are required before institutional deployment.

## Future Enhancements

- Optimized deployment of advanced deep learning models.
- Improved semantic and visual search.
- Real-time messaging.
- Email notifications.
- Institution-specific email verification.
- Abuse reporting and account moderation.
- Ownership dispute resolution.
- Improved accessibility and browser compatibility.
- Advanced recovery analytics.
- Support for multiple campus institutions.

## Project Objective

ReFind aims to reduce the time and effort required to recover lost belongings while creating a more organized, accessible and trustworthy campus lost and found ecosystem.

## Administrator Access

ReFind provides a dedicated administrator dashboard for campus authorities to manage and monitor lost and found activities.

Administrators use the standard login page. Access to administrative features is determined by the assigned account role.

### Administrator Features

- Monitor registered users.
- View lost and found reports.
- Moderate inappropriate or invalid reports.
- Monitor recovery statistics.
- Analyse popular item categories and locations.
- Review administrative audit logs.

Administrator privileges cannot be obtained through standard student registration.

Administrator demo access can be provided privately to authorized hackathon judges upon request.

## Hackathon

Developed for **JioCoder Hackathon 2026**.

---

**ReFind — Find what matters. Recover what is yours.**
