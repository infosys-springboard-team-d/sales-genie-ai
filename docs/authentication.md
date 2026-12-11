# SalesGenie Authentication System

## Overview

The application uses email/password authentication with administrator approval,
role-based authorization, and revocable server-side sessions. The Streamlit UI
calls the FastAPI backend; it does not authenticate users directly against the
database.

Passwords are hashed with Argon2. Successful sign-in creates a random bearer
token and stores only its SHA-256 hash in the database. The raw token is kept in
a browser cookie for refresh persistence and mirrored in Streamlit session
state while the page is active. The cookie expires with the API session
(currently 12 hours); the API validates approval, expiry, and revocation on
every protected request.

The cookie uses `SameSite=Strict`. Set `AUTH_COOKIE_SECURE=true` when serving
the frontend over HTTPS. Local HTTP development defaults to `false` so the
cookie works on localhost. The Streamlit cookie component cannot mark this
cookie `HttpOnly`; therefore deploy only over HTTPS, avoid untrusted scripts,
and treat browser access to the bearer token as a deployment security
limitation.

## Sign-in and approval flow

1. A user requests access with an email and password of at least 12 characters.
   The account is created with role `member` and status `pending`.
2. A pending account cannot sign in. The first administrator is created through
   the interactive CLI below.
3. An administrator reviews pending requests from **Access Requests**. Approval
   changes the status to `approved`; only administrators can review requests.
4. On successful sign-in, the API issues a 12-hour token. The frontend stores
   it in the browser cookie and in `st.session_state["auth_token"]`. After a
   page refresh, the cookie restores the session key and the UI verifies the
   token through `/api/v1/auth/me`.
5. Sign-out revokes the API session and clears both browser cookie and session
   state. Expired, revoked, or no-longer-approved sessions are rejected and
   cleared by the UI.

All approved team members share the same workspace; this implementation does
not provide per-user lead ownership or tenant isolation.

## Database tables

The authentication migration is
[`0005_users_and_auth_sessions.py`](../alembic/versions/0005_users_and_auth_sessions.py).
It adds these tables:

| Table | Columns and purpose |
|---|---|
| `users` | `user_id` primary key; `email`; Argon2 `password_hash`; `role` (`admin` or `member`); `status` (`pending`, `approved`, `rejected`, or `disabled`); optional self-reference `reviewed_by_id`; `reviewed_at`; `created_at`; `updated_at`. A unique expression index prevents duplicate emails after trimming and lowercasing. Check constraints restrict role and status values. |
| `auth_sessions` | `session_id` primary key; `user_id` foreign key to `users` with cascade delete; unique `token_hash`; `expires_at`; `created_at`; nullable `revoked_at`. An index on `(user_id, expires_at)` supports session lookup/cleanup. Raw bearer tokens are not stored. |

Other business tables are not part of the authentication schema. The ORM
definitions are in [`db/models.py`](../db/models.py); database migrations are
managed by Alembic.

## API endpoints

| Endpoint | Access | Behavior |
|---|---|---|
| `POST /api/v1/auth/signup` | Public | Create a pending member request. |
| `POST /api/v1/auth/login` | Public | Verify credentials and approval; issue a bearer token. |
| `GET /api/v1/auth/me` | Authenticated | Return the current account and role. |
| `POST /api/v1/auth/logout` | Authenticated | Revoke the current session. |
| `GET /api/v1/admin/user-requests` | Administrator | List requests by status. |
| `POST /api/v1/admin/user-requests/{user_id}/approve` | Administrator | Approve a pending member. |
| `POST /api/v1/admin/user-requests/{user_id}/reject` | Administrator | Reject a pending member. |

Protected API calls use the `Authorization: Bearer <token>` header. The API
checks the hashed token, expiry, revocation timestamp, user status, and admin
role where applicable.

## Create the first administrator

Start the Compose stack and create the administrator in the backend container:

```sh
docker compose up -d --build
docker compose exec backend python -m alembic current
docker compose exec backend python -m tools.create_admin
```

The CLI prompts for the administrator email and password twice. The password
must be 12–256 characters. It is never supplied as a command-line argument or
printed. The helper normalizes the email and refuses to create a second
administrator or reuse an existing email. No default administrator or password
is seeded.

The backend runs `python -m alembic upgrade head` before starting the API. The
current single Alembic head is `0005_users_auth`, which creates the
authentication tables. To inspect the migration graph from the container, run:

```sh
docker compose exec backend python -m alembic heads
docker compose exec backend python -m alembic current
```

After creating the admin, users can request access from the sign-in page and
the admin can approve them. Do not remove or recreate the database volume
unless intentionally discarding its user accounts and sessions.

## Relevant implementation

- [`api/auth.py`](../api/auth.py): password hashing, signup/login, session
  issuance and validation, logout/revocation, admin checks, and user review.
- [`app.py`](../app.py): cookie restoration, Streamlit session-state handling,
  sign-in UI, and logout cleanup.
- [`ui/client.py`](../ui/client.py): attaches the current bearer token to API
  requests.
- [`main.py`](../main.py): registers auth and admin routes.
- [`tools/create_admin.py`](../tools/create_admin.py): interactive first-admin
  creation.
- [`compose.yaml`](../compose.yaml): passes the cookie security flag to the
  frontend container.

## Validation

Run authentication and migration tests inside the backend container:

```sh
docker compose exec backend python -m pytest tests/api/test_auth.py -q
docker compose exec backend python -m pytest db/tests/test_schema.py -q
```

The auth tests cover pending-account denial, admin approval, role enforcement,
protected routes, and session revocation. Keep production deployments behind
HTTPS and add deployment-appropriate rate limiting, account recovery, and
monitoring before exposing the service publicly.
