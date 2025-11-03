# Fort PriceCompare

Internal Fort Systems platform for automated BOM comparison, offer aggregation, and 3D fabrication quoting.

```
                       +--------------------+
    CSV / UI Upload -->|    FastAPI API     |<-- Celery Worker
                       |  (pricing engine)  |      (quotes, refresh)
                       +---------+----------+
                                 |
                    +------------+-------------+
                    | Postgres (parts, jobs)   |
                    | Redis (tasks, caching)   |
                    +------------+-------------+
                                 |
                     +-----------v-----------+
                     |  Next.js App Router   |
                     |  (BOM + CAD console)  |
                     +-----------------------+
```

## Quick Start

1. Clone the repository and create your environment file:
   ```bash
   cd pricecompare
   cp .env.example .env
   ```
2. (Optional) Add vendor API keys to `.env`.
3. Launch the full stack:
   ```bash
   docker compose up --build
   ```
4. Navigate to:
   - API: http://localhost:8000 (docs at `/docs`, schema at `/openapi.json`)
   - Frontend: http://localhost:3000

## Environment & Credentials

- `DATABASE_URL` / `REDIS_URL` point at Docker services by default, update when running locally without containers.
- `SECRET_KEY` secures session & signing features.
- Vendor API placeholders (`OCTOPART_API_KEY`, `MOUSER_API_KEY`, etc.) enable real integrations when populated; mocked data works without them.
- `API_KEY` (optional) secures agent endpoints via the `X-API-Key` header.
- `CAD_STORAGE_PATH` defaults to `/uploads/cad` (mapped volume) with automatic cleanup after 48 hours.

## Example BOM CSV

```csv
mpn,qty
SN74HC595DR,10
TPS63060DSCR,5
CR0603-FX-1002ELF,200
```

Upload the file on the landing page or via:
```bash
curl -X POST \
  -F "file=@examples/bom.csv" \
  http://localhost:8000/bom/upload
```

## Agent Mode

1. List skills (optionally secured with `API_KEY`):
   ```bash
   curl -H "X-API-Key: <key>" http://localhost:8000/agent/skills
   ```
2. Issue a command:
   ```bash
   curl -X POST \
     -H "Content-Type: application/json" \
     -H "X-API-Key: <key>" \
     -d '{"instruction": "compare mpn TPS63060 qty 25"}' \
     http://localhost:8000/agent/command
   ```
3. Consume agent events for automations:
   ```bash
   curl -H "X-API-Key: <key>" http://localhost:8000/agent/events
   ```

Celery background tasks create `quote_ready`, `quote_failed`, and `bom_refreshed` events; hook these into Slack or internal workflows as needed.

## 3D Quoting Workflow

1. Visit **3D Quotes** in the web UI.
2. Select vendor, process, material, and upload `.STEP`, `.STL`, `.IGES`, `.OBJ`, or zipped assemblies.
3. Backend stores the model under `/uploads/cad/`, creates a `cad_jobs` row, and enqueues `cad.request_quote`.
4. Celery worker calls the vendor adapter (mocked by default) and updates the job with quote totals, lead time, and portal link.
5. Frontend polls `/cad/{jobId}` until status `ready`, presenting the landing cost breakdown.

## Database Bootstrapping

Run the base schema once the stack is healthy:

```bash
docker compose exec db psql -U fort -d pricecompare -f /app/backend/app/sql/001_init.sql
```

Add seed data (parts, skills, events) using standard SQL or SQLAlchemy scripts; the application gracefully handles empty tables.

## Roadmap

- [ ] Real vendor API integrations for quoting and inventory refresh
- [ ] Slack webhook delivery for agent events
- [ ] Supabase / Notion sync endpoints for BOM archives
- [ ] CSV purchase-order export per vendor
- [ ] Historical price charting & analytics

## Development Notes

- SQL migrations live in `backend/app/sql/001_init.sql` (install `pgcrypto` via `CREATE EXTENSION`).
- Celery worker shares the backend image; configure queues in `docker-compose.yml` if scaling out.
- All FastAPI responses use `orjson` with camelCase payloads for seamless consumption from Next.js.
- Unit testing hooks are stubbed; add `pytest` + fixtures for production readiness.
