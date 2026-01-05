# Trading Backend Simulation

A simulated trading backend using FastAPI, implementing core trading workflows with in-memory storage.

## Features
- View financial instruments
- Place BUY/SELL orders (Market/Limit)
- Track order status
- View executed trades and portfolio holdings
- JWT Authentication

## Setup

### Using Docker (Recommended)
1. **Build and Run**:
   ```bash
   docker-compose up --build
   ```
2. The API will be available at `http://localhost:8000`.

### Local Development
1. **Create and activate virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Environment**:
   Ensure you have a MongoDB instance running locally (e.g., via Docker: `docker run -p 27017:27017 mongo`).
   Set `MONGODB_URL` env var if needed.

4. **Run the application**:
   ```bash
   ```bash
   uvicorn app.main:app --reload
   ```

## Usage

1. **Authentication**:
   Get an access token (username: `testuser`, password: `password`):
   ```bash
   curl -X POST "http://127.0.0.1:8000/token" -H  "Content-Type: application/x-www-form-urlencoded" -d "username=testuser&password=password"
   ```
   Use the returned `access_token` in the `Authorization` header for subsequent requests:
   `Authorization: Bearer <access_token>`

2. **API Documentation**:
   Visit `http://127.0.0.1:8000/docs` for the interactive Swagger UI.

## Development
- **Tests**: `pytest`
