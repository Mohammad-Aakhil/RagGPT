# Sequence Diagram Prompt: Authentication

```text
Generate a UML sequence diagram for user authentication in a project called "myGPT".

Participants:
- User
- React Frontend
- FastAPI Backend
- Auth Service
- SQLite Database

Flow 1: Sign up
- User enters email and password
- Frontend sends POST /register
- Backend checks if email exists
- Backend hashes password with bcrypt
- Backend stores new user in SQLite
- Backend returns success

Flow 2: Log in
- User enters email and password
- Frontend sends POST /login
- Backend verifies credentials
- Backend creates JWT token
- Backend returns token
- Frontend stores token

Use standard UML sequence notation.
```
