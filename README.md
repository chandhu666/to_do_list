# To-Do List

The app uses FastAPI for its backend and MongoDB for task storage. The existing
frontend is served by FastAPI at the same origin as the `/api/tasks` endpoints.

## Run locally

1. Install Python dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

2. Start MongoDB locally, or set `MONGODB_URI` to a MongoDB connection string.
   The app uses the `todo_list` database by default; override it with
   `MONGODB_DATABASE` if needed.

3. Start the app from this directory:

   ```powershell
   python -m uvicorn main:app --reload --host 127.0.0.1 --port 3000
   ```

4. Open <http://127.0.0.1:3000>.

The old `database.db` SQLite file is not used by the FastAPI backend and is left
in place; its tasks are not automatically imported into MongoDB.
