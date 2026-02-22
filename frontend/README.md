# Frontend (React + Vite)

This frontend provides the user interface for:

- Landing page
- Dashboard
- Upload documents
- Chat with retrieved context
- Settings

## Tech Stack

- React 19
- Vite
- React Router
- Tailwind (CDN config in `index.html`)

## Routes

Defined in `src/App.jsx`:

- `/` and `/landingpage`
- `/dashboard`
- `/upload-documents`
- `/chat-interface`
- `/settings`

Legacy `.html` aliases are also routed for compatibility.

## Key Modules

- `src/lib/api.js`
  - `uploadPdf(file)` -> `POST /upload`
  - `askQuestion(question, selectedDocumentId)` -> `POST /chat`
- `src/lib/uploadCache.js`
  - 30-minute local cache for uploaded file list/UI.
- `src/pages/UploadDocumentsPage.jsx`
  - Upload flow, validation, progress, cache update.
- `src/pages/ChatInterfacePage.jsx`
  - Chat UI, document dropdown context, source rendering.
- `src/pages/DashboardPage.jsx`
  - Reads recent cached uploads and stats.

## Environment

Create/update `frontend/.env`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

## Run

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

## Quality Commands

```powershell
npm.cmd run lint
npm.cmd run build
```

## UI Behavior Notes

- Upload cache in browser local storage expires after 30 minutes.
- Chat header context dropdown is populated from cached uploaded files.
- User messages are right-aligned; assistant messages are left-aligned.
- Bottom message composer is floating and compact (single-line style).
