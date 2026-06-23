# Micro Bridge API & DB

Micro Bridge API & DB is a secure, lightweight Docker-native architecture coupling FastAPI (Async) and PostgreSQL using localized networks and hidden environments for grid telemetry.

---

##  Infrastructure & Design Principles

- **Network Isolation:** Database (`db-server`) is completely isolated. Only accessible by the `api-server` through the private bridge network.
- **Docker Embedded DNS:** Containers talk to each other using service names (`db-server:5432`) instead of dynamic, changing IP addresses.
- **Environment Confidentiality:** Production secrets are hidden in a local `.env` file and never pushed to GitHub.

---

##  Data Flow Architecture (Pipeline)

For anyone building a similar IoT or grid monitoring system, the data flows through these clean architectural layers:

1. **Edge/Sensor Layer:** Field devices (e.g., Transformer sensors or System-Sentinel bash scripts) collect raw grid metrics (load, temperature).
2. **Network/Transport Layer:** Data is transmitted securely over HTTP via a JSON payload.
3. **Ingestion Layer (FastAPI + Pydantic):** FastAPI intercepts the request. **Pydantic** steps in immediately as a gatekeeper to validate data types (e.g., ensuring `load_percentage` is a float) before passing it to the logic.
4. **ORM Layer (SQLAlchemy Async):** Validated data is mapped to an asynchronous database model.
5. **Persistence Layer (PostgreSQL):** The engine commits the record securely into the isolated `db-server`.

---

##  How to Design the `main.py` (Blueprint)

When developing a similar system, structure your `main.py` using these core pillars:
- **Lifespan Events:** Use `asynccontextmanager` to initialize database connection pools smoothly on startup and close them safely on shutdown.
- **Pydantic Schemas:** Separate your database tables from request payloads using Pydantic models to catch malformed data early.
- **Smart Status Calculation:** Instead of blindly storing raw data, insert simple conditional logic (e.g., if load > 90%, flag as `CRITICAL`) at the endpoint level to create automated alarms.

---

##  Setup & Deployment

### 1. Environment Configuration
Create a local `.env` file in the root directory (Do **NOT** commit this to Git):
```env
SECURE_USER=transformer_admin
SECURE_PASS=your_secure_password
SECURE_DB=telemetry_db

```

### 2. Run

```bash
docker compose up -d

```

Access the interactive dashboard at: `http://<server_ip>/docs`

---

##  How to Use the Dashboard (User Guide)

The Swagger UI (`/docs`) acts as your interactive field operations terminal:

* **Sending Data (`POST /telemetry`):** Click "Try it out", fill the JSON body with your transformer metrics (Asset name, load, temp), and hit "Execute". The API validates it and drops it into the database.
* **Reading Logs (`GET /telemetry/history`):** Hit "Execute" to fetch the latest telemetry data log straight from the database.
* **Monitoring Alarms (`GET /telemetry/alerts`):** Instantly filter and isolate only the assets that are operating under `CRITICAL` conditions.

---

##  Quick DevOps Reminders (Troubleshooting)

* **Database Race Condition (`ConnectionRefusedError`)**
* *Fix:* Added `healthcheck` to `db-server` and `condition: service_healthy` to `api-server` to force the API to wait for the DB to initialize.


* **Network Label Conflict**
* *Fix:* Deleted manual CLI network (`docker network rm`) and let Docker Compose handle the bridge creation naturally.


* **FastAPI CLI Standard Package Error**
* *Fix:* Overrode default `fastapi run` container command inside `docker-compose.yaml` to use standard Uvicorn directly:
`command: uvicorn main:app --host 0.0.0.0 --port 80`



---

## 📈 Horizontal Scaling

Scale the API layer instantly to handle 100x more telemetry traffic without modifying code:

```bash
docker compose up -d --scale api-server=3

```
