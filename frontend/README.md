# Ask NSUT

Run the V5 FastAPI server from backend with `python -m uvicorn app:app --host 127.0.0.1 --port 8000`. Use one worker so the model loads once.

In this folder run `npm ci` and `npm run dev -- --port 5173 --strictPort`. Open http://localhost:5173. A health check runs every 15 seconds. The client only sends the current question to POST /chat, and does not save conversations. Previously stored browser data from older versions is untouched.

The default API is http://127.0.0.1:8000. Set VITE_API_URL before building for a different host and allow the frontend origin in FastAPI. Links under retrieved pages identify the NSUT passages provided to the model. Verify current notices on the university site.

Run `npm run lint` and `npm run build` before publishing changes.
