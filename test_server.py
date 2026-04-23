from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

@app.get("/")
async def root():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Test Server</title>
    </head>
    <body>
        <h1>Test Server is Working!</h1>
        <p>FastAPI server is running properly.</p>
    </body>
    </html>
    """)

@app.get("/api/test")
async def test():
    return {"status": "ok", "message": "Test API is working"}