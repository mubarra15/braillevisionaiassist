
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="BrailleVision AI",
    description="Accessible Braille and Voice Assistant",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {
        "project": "BrailleVision AI",
        "status": "Running",
        "message": "Welcome to BrailleVision AI!"
    }

@app.get("/health")
def health():
    return {"status": "OK"}
