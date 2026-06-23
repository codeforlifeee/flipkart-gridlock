"""
TrafficVision AI — API Routes
FastAPI endpoints for the traffic violation detection system.
"""
import os
import sys
import cv2
import time
import uuid
import numpy as np
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, UploadFile, File, Query, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.database import get_db, Violation, Vehicle, Evidence, AnalyticsSnapshot
from backend.config import EVIDENCE_DIR
from backend.api.schemas import (
    AnalysisResponse, ViolationListResponse, AnalyticsResponse,
    ModelHealthResponse, SystemStatusResponse
)

# Add project root to path for OCR pipeline imports
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

router = APIRouter()

# These will be set by main.py at startup
model_manager = None
violation_detector = None
preprocessor = None
evidence_generator = None
ocr_detector = None
ocr_enhancer = None
ocr_recognizer = None
ocr_validator = None
start_time = time.time()


def set_dependencies(mm, vd, pp, eg, od, oe, orec, ov):
    """Set module-level dependencies from main.py."""
    global model_manager, violation_detector, preprocessor, evidence_generator
    global ocr_detector, ocr_enhancer, ocr_recognizer, ocr_validator
    model_manager = mm
    violation_detector = vd
    preprocessor = pp
    evidence_generator = eg
    ocr_detector = od
    ocr_enhancer = oe
    ocr_recognizer = orec
    ocr_validator = ov


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_image(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Analyze a traffic image for violations.
    Full pipeline: preprocess → detect → violations → OCR → evidence
    """
    t_start = time.time()
    image_id = str(uuid.uuid4())[:12]

    # Read image
    contents = await file.read()
    nparr = np.frombuffer(contents, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if image is None:
        raise HTTPException(status_code=400, detail="Invalid image file")

    # 1. Preprocess
    processed = preprocessor.preprocess(image) if preprocessor else image

    # 2. Vehicle Detection
    vehicle_dets = model_manager.vehicle_detector.detect(processed) if model_manager else []

    # 3. People Detection
    people_dets = model_manager.people_detector.detect(processed, filter_persons_only=True) if model_manager else []

    # 4. Helmet Detection (on full image)
    helmet_dets = model_manager.helmet_detector.detect(processed) if model_manager else []

    # 5. Seatbelt Detection (on full image)
    seatbelt_dets = model_manager.seatbelt_detector.detect(processed) if model_manager else []

    # 6. Violation Detection
    violations = []
    if violation_detector:
        violations = violation_detector.detect_all_violations(
            vehicle_detections=vehicle_dets,
            people_detections=people_dets,
            helmet_detections=helmet_dets,
            seatbelt_detections=seatbelt_dets,
        )

    # 7. OCR — License Plate Recognition
    plate_numbers = []
    for v_det in vehicle_dets[:5]:  # Process top 5 vehicles
        crop = v_det.get("crop")
        if crop is not None and crop.size > 0:
            plate_num = _run_ocr_pipeline(crop)
            if plate_num:
                plate_numbers.append(plate_num)
                v_det["plate_number"] = plate_num

    # 8. Evidence Generation
    evidence_data = None
    if violations and evidence_generator:
        for v in violations:
            ev = evidence_generator.generate_evidence_card(
                original_image=image,
                violation_data=v,
                vehicle_detections=vehicle_dets,
                people_detections=people_dets,
                helmet_detections=helmet_dets,
                seatbelt_detections=seatbelt_dets,
            )
            evidence_data = ev

            # Save to database
            _save_violation_to_db(db, v, ev, plate_numbers)

    # Even if no violations, save the analysis for stats
    if not violations and vehicle_dets:
        for v_det in vehicle_dets[:3]:
            _save_vehicle_to_db(db, v_det, plate_numbers)

    processing_time = (time.time() - t_start) * 1000

    # Clean response (remove numpy arrays)
    clean_vehicles = [{k: v for k, v in d.items() if k != "crop"} for d in vehicle_dets]
    clean_people = [{k: v for k, v in d.items() if k != "crop"} for d in people_dets]

    return AnalysisResponse(
        success=True,
        image_id=image_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
        processing_time_ms=round(processing_time, 2),
        vehicles_detected=len(vehicle_dets),
        people_detected=len(people_dets),
        violations_found=len(violations),
        vehicle_detections=clean_vehicles,
        people_detections=clean_people,
        helmet_detections=helmet_dets,
        seatbelt_detections=seatbelt_dets,
        violations=violations,
        evidence=evidence_data,
        plate_numbers=plate_numbers,
    )


@router.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    """Upload an image for storage (without analysis)."""
    contents = await file.read()
    filename = f"{uuid.uuid4()[:8]}_{file.filename}"
    filepath = os.path.join(EVIDENCE_DIR, filename)
    with open(filepath, "wb") as f:
        f.write(contents)
    return {"success": True, "filename": filename, "path": filepath}


@router.get("/violations")
async def get_violations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    violation_type: str = Query(None),
    date_from: str = Query(None),
    date_to: str = Query(None),
    min_confidence: float = Query(None),
    vehicle_type: str = Query(None),
    db: Session = Depends(get_db),
):
    """Get paginated violations with filters."""
    query = db.query(Violation)

    if violation_type:
        query = query.filter(Violation.violation_type == violation_type)
    if vehicle_type:
        query = query.filter(Violation.vehicle_type == vehicle_type)
    if min_confidence:
        query = query.filter(Violation.confidence >= min_confidence)
    if date_from:
        try:
            df = datetime.fromisoformat(date_from)
            query = query.filter(Violation.timestamp >= df)
        except ValueError:
            pass
    if date_to:
        try:
            dt = datetime.fromisoformat(date_to)
            query = query.filter(Violation.timestamp <= dt)
        except ValueError:
            pass

    total = query.count()
    violations = (
        query.order_by(Violation.timestamp.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "violations": [
            {
                "id": v.id,
                "violation_type": v.violation_type,
                "confidence": v.confidence,
                "reason": v.reason,
                "timestamp": v.timestamp.isoformat() if v.timestamp else None,
                "vehicle_type": v.vehicle_type,
                "plate_number": v.plate_number,
                "image_path": v.image_path,
                "metadata": v.metadata_json,
            }
            for v in violations
        ],
    }


@router.get("/analytics")
async def get_analytics(db: Session = Depends(get_db)):
    """Get analytics dashboard data."""
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    total = db.query(Violation).count()
    today = db.query(Violation).filter(Violation.timestamp >= today_start).count()

    # Violation type distribution
    type_counts = (
        db.query(Violation.violation_type, func.count(Violation.id))
        .group_by(Violation.violation_type)
        .all()
    )
    violation_dist = {t: c for t, c in type_counts}

    # Vehicle type distribution
    vehicle_counts = (
        db.query(Violation.vehicle_type, func.count(Violation.id))
        .filter(Violation.vehicle_type.isnot(None))
        .group_by(Violation.vehicle_type)
        .all()
    )
    vehicle_dist = {t: c for t, c in vehicle_counts}

    # Confidence stats
    conf_stats = db.query(
        func.avg(Violation.confidence),
        func.min(Violation.confidence),
        func.max(Violation.confidence),
    ).first()

    # Recent violations
    recent = (
        db.query(Violation)
        .order_by(Violation.timestamp.desc())
        .limit(10)
        .all()
    )

    # Hourly trend (last 24 hours)
    hourly = []
    for h in range(24):
        hour_start = today_start + timedelta(hours=h)
        hour_end = hour_start + timedelta(hours=1)
        count = db.query(Violation).filter(
            Violation.timestamp >= hour_start,
            Violation.timestamp < hour_end
        ).count()
        hourly.append({"hour": h, "count": count})

    # Daily trend (last 7 days)
    daily = []
    for d in range(7):
        day_start = today_start - timedelta(days=d)
        day_end = day_start + timedelta(days=1)
        count = db.query(Violation).filter(
            Violation.timestamp >= day_start,
            Violation.timestamp < day_end
        ).count()
        daily.append({
            "date": day_start.strftime("%Y-%m-%d"),
            "count": count
        })

    return {
        "total_violations": total,
        "today_violations": today,
        "violation_distribution": violation_dist,
        "vehicle_distribution": vehicle_dist,
        "confidence_stats": {
            "avg": round(conf_stats[0] or 0, 4),
            "min": round(conf_stats[1] or 0, 4),
            "max": round(conf_stats[2] or 0, 4),
        },
        "recent_violations": [
            {
                "id": v.id,
                "type": v.violation_type,
                "confidence": v.confidence,
                "timestamp": v.timestamp.isoformat() if v.timestamp else None,
                "vehicle_type": v.vehicle_type,
                "plate_number": v.plate_number,
            }
            for v in recent
        ],
        "hourly_trend": hourly,
        "daily_trend": daily,
    }


@router.get("/evidence/{evidence_id}")
async def get_evidence(evidence_id: str, db: Session = Depends(get_db)):
    """Get evidence details by ID."""
    evidence = db.query(Evidence).filter(Evidence.id == evidence_id).first()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")

    return {
        "id": evidence.id,
        "violation_type": evidence.violation_type,
        "vehicle_type": evidence.vehicle_type,
        "plate_number": evidence.plate_number,
        "confidence": evidence.confidence,
        "timestamp": evidence.timestamp.isoformat() if evidence.timestamp else None,
        "annotated_image_url": f"/evidence/image/{os.path.basename(evidence.annotated_image_path)}" if evidence.annotated_image_path else None,
        "card_image_url": f"/evidence/image/{os.path.basename(evidence.image_path)}" if evidence.image_path else None,
        "detections": evidence.detections_json,
    }


@router.get("/evidence/image/{filename}")
async def get_evidence_image(filename: str):
    """Serve evidence images."""
    filepath = os.path.join(EVIDENCE_DIR, filename)
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(filepath, media_type="image/jpeg")


@router.get("/models")
async def get_model_health():
    """Get model health status."""
    if model_manager:
        return model_manager.health_check()
    return {"initialized": False, "models": {}, "load_times": {}}


@router.get("/status")
async def get_system_status(db: Session = Depends(get_db)):
    """Get system status."""
    uptime = time.time() - start_time
    total_violations = db.query(Violation).count()
    total_evidence = db.query(Evidence).count()

    # Estimate disk usage of evidence directory
    disk_mb = 0
    if os.path.exists(str(EVIDENCE_DIR)):
        for f in os.listdir(str(EVIDENCE_DIR)):
            fp = os.path.join(str(EVIDENCE_DIR), f)
            if os.path.isfile(fp):
                disk_mb += os.path.getsize(fp) / (1024 * 1024)

    return {
        "status": "operational",
        "uptime_seconds": round(uptime, 2),
        "models_loaded": model_manager.all_loaded if model_manager else False,
        "database_connected": True,
        "total_violations": total_violations,
        "total_evidence": total_evidence,
        "disk_usage_mb": round(disk_mb, 2),
    }


# ─── Helper Functions ─────────────────────────────────────────

def _run_ocr_pipeline(vehicle_crop: np.ndarray) -> str:
    """Run the OCR pipeline on a vehicle crop."""
    try:
        if ocr_detector is None:
            return ""

        plates = ocr_detector.detect_plate(vehicle_crop)
        if not plates:
            return ""

        if not ocr_detector.model_loaded:
            # Fallback to OCR on the whole vehicle crop
            plate_crop = vehicle_crop
        else:
            best_bbox = plates[0]["bbox"]
            plate_crop = ocr_detector.get_plate_crop(vehicle_crop, best_bbox)

        if plate_crop is None or plate_crop.size == 0:
            return ""

        # Enhance
        if ocr_enhancer:
            enhanced = ocr_enhancer.deskew_and_enhance(plate_crop)
        else:
            enhanced = plate_crop

        # OCR
        if ocr_recognizer:
            results = ocr_recognizer.recognize_text(enhanced)
            raw_text = ocr_recognizer.get_full_plate_string(results)

            if raw_text and ocr_validator:
                corrected = ocr_validator.correct_format(raw_text)
                if ocr_validator.is_valid_plate(corrected):
                    return corrected
                return raw_text
            return raw_text

        return ""
    except Exception as e:
        print(f"[OCR] Error: {e}")
        return ""


def _save_violation_to_db(db: Session, violation: dict, evidence_data: dict, plates: list):
    """Save a violation and its evidence to the database."""
    try:
        # Create vehicle record
        vehicle = Vehicle(
            vehicle_type=violation.get("vehicle_type", "unknown"),
            plate_number=plates[0] if plates else None,
            bbox=violation.get("bbox"),
        )
        db.add(vehicle)
        db.flush()

        # Create evidence record
        ev = Evidence(
            violation_type=violation.get("type"),
            vehicle_type=violation.get("vehicle_type"),
            plate_number=plates[0] if plates else None,
            confidence=violation.get("confidence"),
            image_path=evidence_data.get("card_image_path", ""),
            annotated_image_path=evidence_data.get("annotated_image_path", ""),
            detections_json=violation,
        )
        db.add(ev)
        db.flush()

        # Create violation record
        v = Violation(
            violation_type=violation.get("type"),
            confidence=violation.get("confidence", 0),
            reason=violation.get("reason", ""),
            vehicle_id=vehicle.id,
            vehicle_type=violation.get("vehicle_type"),
            plate_number=plates[0] if plates else None,
            image_path=evidence_data.get("card_image_path", ""),
            evidence_id=ev.id,
            bbox=violation.get("bbox"),
            metadata_json=violation,
        )
        db.add(v)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"[DB] Error saving violation: {e}")


def _save_vehicle_to_db(db: Session, vehicle_det: dict, plates: list):
    """Save a detected vehicle to the database."""
    try:
        vehicle = Vehicle(
            vehicle_type=vehicle_det.get("vehicle_type", "unknown"),
            plate_number=vehicle_det.get("plate_number") or (plates[0] if plates else None),
            bbox=vehicle_det.get("bbox"),
        )
        db.add(vehicle)
        db.commit()
    except Exception as e:
        db.rollback()
        print(f"[DB] Error saving vehicle: {e}")
