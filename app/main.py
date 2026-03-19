import os
import uuid
import shutil
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse
from app.tryon import generate_jewelry_tryon
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Allow frontend origins
origins = [
    "http://127.0.0.1:5500",
    "http://localhost:5500",
    "http://localhost:3000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure tmp and results folder exist
TMP_DIR = os.path.join(os.getcwd(), "tmp")
os.makedirs(TMP_DIR, exist_ok=True)

RESULTS_DIR = os.path.join(os.getcwd(), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

@app.post("/jewelry-tryon")
async def jewelry_tryon_endpoint(
    hand_image: UploadFile = File(...),
    jewelry_image: UploadFile = File(...),
    jewelry_type: str = Form("ring")  # "ring" or "bracelet"
):
    hand_path = os.path.join(TMP_DIR, f"{uuid.uuid4()}_{hand_image.filename}")
    jewelry_path = os.path.join(TMP_DIR, f"{uuid.uuid4()}_{jewelry_image.filename}")

    try:
        # Save uploaded files
        with open(hand_path, "wb") as f:
            shutil.copyfileobj(hand_image.file, f)

        with open(jewelry_path, "wb") as f:
            shutil.copyfileobj(jewelry_image.file, f)

        # Generate AI result
        result_bytes = generate_jewelry_tryon(hand_path, jewelry_path)

        # Save result to results folder
        result_filename = f"{jewelry_type}_tryon_{uuid.uuid4()}.png"
        result_path = os.path.join(RESULTS_DIR, result_filename)
        with open(result_path, "wb") as f:
            f.write(result_bytes)

        return {
            "success": True,
            "saved_path": result_path
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )

    finally:
        if os.path.exists(hand_path):
            os.remove(hand_path)
        if os.path.exists(jewelry_path):
            os.remove(jewelry_path)