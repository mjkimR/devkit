---
id: ARCH-08-cross-cutting
title: Cross-cutting Concepts
summary: "Concepts that apply across the system: security, errors, logging, configuration and conventions."
status: planned
---

# [ARCH-08-cross-cutting] Cross-cutting Concepts

- **arc42**: §8 Cross-cutting Concepts

---

## 1. Authentication & Authorization
- **User Authentication**: <!-- e.g., JWT Bearer Token, Session Cookie -->
  - Access Token TTL and transport mechanism
  - Refresh Token TTL and storage policy
- **Machine-to-Machine (M2M)**: <!-- API Key, mTLS, etc. -->
- **Authorization (RBAC / ABAC)**: <!-- Role and permission models -->

---

## 2. Common Error Standards
- **Error Response Format**: RFC 7807 (Problem Details) or consistent JSON error payload schema.
- **HTTP Status Code Mapping**:
  - `400 Bad Request`: Client syntax / validation errors
  - `401 Unauthorized`: Authentication failure (missing / expired token)
  - `403 Forbidden`: Insufficient permissions
  - `404 Not Found`: Target resource not found
  - `409 Conflict`: State conflict (duplicate key, lock contention)
  - `500 Internal Server Error`: Unhandled server-side exception

---

## 3. Observability & Logging
1. **Structured JSON Logging**:
   - Production logs output single-line JSON format (`MUST`).
   - Common fields: `timestamp`, `level`, `trace_id` (or `request_id`), `message`.
2. **PII Masking**:
   - Sensitive personal information (passwords, resident numbers, credit card numbers) must never be logged in plain text (`MUST NOT`).

---

## 4. Transaction Management & Consistency Guarantees
- **Internal Transactions**: ACID transaction boundaries within DB (commit per UseCase boundary).
- **External Transactions**: Compensating transactions or idempotency enforcement for external integrations.
