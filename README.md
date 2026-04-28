# vitaltrack-doctor

Telegram bot for doctors — companion to [vitaltrack-patient](https://github.com/thothlab/vitaltrack-patient).

Doctors review their patients' reports, receive alerts, and manage invites (link new patients, invite colleagues). Patient identities and medical records live in the patient service; this service stores only doctor identity and a denormalized mirror of doctor↔patient links.

## Status

**Phase 0** — skeleton. `/start` + consent + `/myid` + `/help` + `/cancel` + `/forget_me`. No patient list yet.

## Stack

- Python 3.12, FastAPI, aiogram 3
- PostgreSQL 16, Redis 7, Alembic
- Docker Compose

## Local run

1. Copy and fill in env:
   ```sh
   cp .env.example .env
   # set BOT_TOKEN, WEBHOOK_BASE_URL (ngrok), WEBHOOK_SECRET, INTERNAL_API_TOKEN
   ```
2. Create the shared docker network (once on the host, if not already):
   ```sh
   docker network create vitaltrack-net
   ```
3. Bring up:
   ```sh
   docker compose up -d --build
   ```
4. Logs:
   ```sh
   docker compose logs -f api
   ```

The API exposes:
- `POST /telegram/webhook` — Telegram updates
- `GET /healthz`
- `GET /api/v1/ping` — gated by `INTERNAL_API_TOKEN`

## Cross-service contract

This service owns: doctor identity, doctor↔patient linkage (mirror), invites for colleagues / new patients.
The patient service owns: patient identity, consent, profile, medical records.

Both services share a single `INTERNAL_API_TOKEN` and call each other via `PEER_API_BASE_URL` over the shared `vitaltrack-net` docker network.

## Roadmap

- **Phase 1** — invites and patient↔doctor linkage with cross-service redeem.
- **Phase 2** — patient list, basic patient details fetched from peer.
- **Phase 3** — `/report` (PDF/JSON via patient service), inbound alert delivery.
- **Phase 4** — colleague flows, supervisory hierarchies if needed.
