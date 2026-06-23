"""
TrafficVision AI — Main Application
FastAPI entry point with model loading and CORS setup.
"""
import os
import sys
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Add parent directory to path for OCR imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from backend.config import CORS_ORIGINS, EVIDENCE_DIR, API_HOST, API_PORT
from backend.database import init_db
from backend.models.model_manager import ModelManager
from backend.violations.detector import ViolationDetector
from backend.processing.preprocessor import ImagePreprocessor
from backend.processing.evidence import EvidenceGenerator
from backend.api.routes import router, set_dependencies


# ─── OCR Pipeline Import ─────────────────────────────────────
try:
    from ocr_pipeline.detector import PlateDetector
    from ocr_pipeline.enhancement import PlateEnhancer
    from ocr_pipeline.recognizer import PlateRecognizer
    from ocr_pipeline.validator import PlateValidator
    # Force OCR to False to prevent OOM crashes on constrained environments
    OCR_AVAILABLE = False
except ImportError as e:
    print(f"[Main] OCR pipeline not available: {e}")
    OCR_AVAILABLE = False


# ─── Global State ─────────────────────────────────────────────
model_manager = ModelManager()
violation_detector = ViolationDetector()
preprocessor = ImagePreprocessor()
evidence_generator = EvidenceGenerator()

ocr_detector = None
ocr_enhancer = None
ocr_recognizer = None
ocr_validator = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # ── Startup ──
    print("=" * 60)
    print("  TrafficVision AI — Starting Up")
    print("=" * 60)

    t_start = time.time()

    # Initialize database
    print("[Startup] Initializing database...")
    init_db()

    # Load all models
    print("[Startup] Loading detection models...")
    model_manager.load_all()

    # Initialize OCR pipeline
    global ocr_detector, ocr_enhancer, ocr_recognizer, ocr_validator
    if OCR_AVAILABLE:
        print("[Startup] Initializing OCR pipeline...")
        try:
            ocr_detector = PlateDetector(model_path='dummy_plate_model.pt', conf_threshold=0.5)
            ocr_enhancer = PlateEnhancer()
            # Note: EasyOCR initialization can be slow
            ocr_recognizer = PlateRecognizer(use_gpu=False)
            ocr_validator = PlateValidator()
            print("[Startup] OCR pipeline initialized")
        except Exception as e:
            print(f"[Startup] OCR initialization failed: {e}")
    else:
        print("[Startup] OCR pipeline not available")

    # Set dependencies for routes
    set_dependencies(
        model_manager, violation_detector, preprocessor, evidence_generator,
        ocr_detector, ocr_enhancer, ocr_recognizer, ocr_validator
    )

    elapsed = time.time() - t_start
    print(f"[Startup] Complete in {elapsed:.1f}s")
    print(f"[Startup] Models loaded: {model_manager.all_loaded}")
    print("=" * 60)
    print(f"  TrafficVision AI — Ready at http://{API_HOST}:{API_PORT}")
    print(f"  Swagger Docs at http://{API_HOST}:{API_PORT}/docs")
    print("=" * 60)

    yield

    # ── Shutdown ──
    print("[Shutdown] TrafficVision AI shutting down...")


# ─── App Creation ─────────────────────────────────────────────
app = FastAPI(
    title="TrafficVision AI",
    description="Automated Photo Identification and Classification for Traffic Violations Using Computer Vision",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files for evidence images
os.makedirs(str(EVIDENCE_DIR), exist_ok=True)
app.mount("/evidence/images", StaticFiles(directory=str(EVIDENCE_DIR)), name="evidence_images")

# Routes
app.include_router(router, prefix="/api")


# ─── Root endpoint ────────────────────────────────────────────
@app.get("/")
async def root():
    return {
        "name": "TrafficVision AI",
        "version": "1.0.0",
        "description": "Automated Traffic Violation Detection System",
        "docs": "/docs",
        "api_prefix": "/api",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host=API_HOST, port=API_PORT, reload=True)
