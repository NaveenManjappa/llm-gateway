# LLM Gateway — Auth Lab Design

A hands-on project to learn **authentication (AuthN)** and **authorisation (AuthZ)** with FastAPI.
The goal is understanding, not features. Every feature exists to teach one concept.

---

## 1. The idea

An internal **LLM Gateway**: one API that staff and AI agents call to use language models safely.

- Users send a prompt and get a reply. The LLM is **mocked** (echo), so there is no cost.
- Users see **only their own** chat history.
- Two model tiers: **basic** (everyone) and **premium** (some users only).
- **Admins** manage user tiers and see **usage counts**. They never see prompt content.
- *(Phase 2)* An **AI agent** calls the gateway with its own identity. No human involved.

---

## 2. The parties (airport analogy)

| Party | Airport equivalent | Job | OAuth2 name |
|---|---|---|---|
| User | Passenger | Owns the account, proves identity | Resource Owner |
| Client | Travel app | Calls the API for the user (Swagger UI, CLI, AI agent) | Client |
| Identity Provider (IdP) | Check-in desk | Checks credentials, issues signed tokens | Authorization Server |
| Token (JWT) | Boarding pass | Signed proof of identity + permissions, with expiry | Access Token |
| API Gateway | Security | Rejects bad tokens early, rate limits, routes | — |
| Our API | Gate agent + plane | Checks permissions, serves data | Resource Server |
| User store | Passport database | Users + hashed passwords | — |
| Policy | Seat-class rules | Roles, scopes, ownership rules | — |

**Key insight:** whoever *issues* tokens is separate from whoever *checks* them.
The API never needs the password. It only trusts the token's signature.

**AuthN = "Who are you?"** → failure is **401 Unauthorized**.
**AuthZ = "What may you do?"** → failure is **403 Forbidden** (or 404 to hide that a resource exists).

---

## 3. Tech stack

### Phase 1 — build our own IdP (learn the mechanics)

| Party | Tool | Role |
|---|---|---|
| Client | Swagger UI (`/docs`) | Manual testing, "Authorize" button |
| IdP | FastAPI auth routes + pwdlib (Argon2) + PyJWT | Hash passwords, verify login, sign tokens |
| User store | SQLite + SQLModel | Users, chat history |
| Resource server | FastAPI routes + dependencies (`deps.py`) | Validate token, apply policy |
| Tooling | uv, Pyright, pytest | Env, type checks, verification tests |

### Phase 2 — production-style infrastructure

| Party | Tool | What changes |
|---|---|---|
| IdP + user store | Microsoft Entra ID | Our login code is removed. Entra issues tokens |
| API Gateway | Azure API Management | Validates JWT at the edge, rate limits |
| Resource server | FastAPI | Only *validates* Entra tokens (signature via JWKS, issuer, audience) |
| Hosting | Azure App Service (Linux, Python) | Runs FastAPI from source — no Docker needed |

---

## 4. Data model (Phase 1)

**User**
- `id`, `username` (unique), `password_hash`
- `role`: `user` | `admin`
- `tier`: `basic` | `premium`

**ChatMessage**
- `id`, `user_id` (owner), `model`, `prompt`, `response`, `created_at`

---

## 5. API (Phase 1 target)

| Method | Path | Who can call | Concept |
|---|---|---|---|
| GET | `/health` | Anyone | Public endpoint |
| POST | `/auth/register` | Anyone | Password hashing |
| POST | `/auth/token` | Anyone (form: username, password) | Login, issue JWT |
| POST | `/auth/refresh` | Holder of refresh token | Token lifetimes |
| GET | `/users/me` | Logged-in user | Read identity from token |
| POST | `/chat` | Logged-in user with model scope | AuthN + scopes |
| GET | `/chats` | Logged-in user (own only) | Ownership |
| GET | `/chats/{id}` | Owner only | Ownership (404 for others) |
| GET | `/admin/usage` | Admin | RBAC — counts only, no content |
| PATCH | `/admin/users/{id}/tier` | Admin | RBAC |

---

## 6. Folder layout

```
llm-gateway/
  DESIGN.md
  pyproject.toml
  app/
    main.py          # app + routers
    config.py        # secret key, token expiry (from env)
    db.py            # engine + session
    models.py        # User, ChatMessage
    security.py      # hashing + JWT create/decode
    deps.py          # get_current_user, require_role, require_scope
    llm.py           # mocked LLM
    routers/
      auth.py
      chat.py
      admin.py
  tests/             # pytest verification (written by mentor)
```

`deps.py` is the heart. All AuthN/AuthZ lives in FastAPI dependencies, so routes stay clean.

---

## 7. Milestones

### Phase 1 — self-built auth
| # | Milestone | Concept learned |
|---|---|---|
| 0 | Skeleton: uv project, FastAPI, `/health` | Setup |
| 1 | Mocked `/chat`, no auth | See the problem: anyone can call it |
| 2 | `/auth/register` with hashed passwords | Hashing vs encryption |
| 3 | `/auth/token` issues a JWT | Signing, claims, expiry |
| 4 | Protect `/chat`, add `/users/me` | Bearer tokens, `get_current_user` |
| 5 | Chat history, own-only access | Ownership checks |
| 6 | Admin role: usage + tier management | RBAC |
| 7 | Scopes `models:basic` / `models:premium` | Fine-grained permissions |
| 8 | Refresh tokens + logout | Short-lived access, revocation |

### Phase 2 — Entra ID + gateway
| # | Milestone | Concept learned |
|---|---|---|
| 9 | Register API in Entra, expose scopes, validate Entra tokens | OIDC, JWKS, issuer/audience |
| 10 | Swagger login via Entra (auth code + PKCE) | Delegated user access |
| 11 | AI agent app with client credentials + app roles | Machine identity |
| 12 | Azure API Management in front (validate-jwt, rate limit) | Edge security |
| 13 | Deploy to Azure App Service (code deploy, Easy Auth off) | Putting it together |

---

## 8. Ways of working

- One small step at a time. Next step only after "done".
- Each step: goal, why, hints, docs, how to check.
- Naveen tests manually in **Swagger UI**.
- Mentor adds **pytest** checks in `tests/` to verify each milestone.
- Out of scope: frontend, real LLM calls, multi-tenancy.
