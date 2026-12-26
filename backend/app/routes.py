import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session
from .database import get_db
from .models import Lead, StatusEnum
from .schemas import (
    ALLOWED_STATUS_TRANSITIONS,
    LeadCreate,
    LeadResponse,
    LeadUpdate,
    expected_priority,
)

logger = logging.getLogger("lead_automation")
router = APIRouter(prefix="/leads", tags=["Leads"])

@router.post("", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
def create_lead(payload: LeadCreate, db: Session = Depends(get_db)):
    normalized_email = payload.email.lower()
    logger.info(
        "INFO Lead received: email=%s score=%d priority=%s",
        normalized_email,
        payload.score,
        payload.priority.value,
    )

    existing_lead = db.query(Lead).filter(Lead.email == normalized_email).first()
    if existing_lead:
        logger.error("ERROR Duplicate lead: email=%s", normalized_email)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A lead with email '{normalized_email}' already exists.",
        )

    new_lead = Lead(
        name=payload.name,
        email=normalized_email,
        company=payload.company,
        message=payload.message,
        score=payload.score,
        priority=payload.priority,
        status=StatusEnum.NEW,
    )

    try:
        db.add(new_lead)
        db.commit()
        db.refresh(new_lead)
        logger.info("INFO Lead stored: ID=%d priority=%s", new_lead.id, new_lead.priority.value)
        return new_lead
    except IntegrityError:
        db.rollback()
        logger.error("ERROR Duplicate lead (IntegrityError): email=%s", normalized_email)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A lead with email '{normalized_email}' already exists.",
        )
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("ERROR Database unavailable while creating lead: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database unavailable while creating lead.",
        )

@router.get("", response_model=list[LeadResponse])
def get_all_leads(db: Session = Depends(get_db)):
    try:
        return db.query(Lead).order_by(Lead.created_at.desc()).all()
    except SQLAlchemyError as exc:
        logger.error("ERROR Database unavailable while fetching leads: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database unavailable while fetching leads.",
        )

@router.get("/{lead_id}", response_model=LeadResponse)
def get_lead_by_id(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lead with id {lead_id} not found.",
        )
    return lead

@router.put("/{lead_id}", response_model=LeadResponse)
def update_lead(lead_id: int, payload: LeadUpdate, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lead with id {lead_id} not found.",
        )

    updates = payload.model_dump(exclude_unset=True)

    # 1. Enforce valid status transition rules
    if "status" in updates and updates["status"] is not None:
        new_status = updates["status"]
        allowed = ALLOWED_STATUS_TRANSITIONS.get(lead.status, set())
        if new_status not in allowed:
            logger.error(
                "ERROR Invalid status transition for ID=%d: %s -> %s",
                lead.id,
                lead.status.value,
                new_status.value,
            )
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Invalid status transition from '{lead.status.value}' to '{new_status.value}'.",
            )

    # 2. Prevent score/priority inconsistency when only one is provided
    if "score" in updates and updates["score"] is not None:
        updates["priority"] = expected_priority(updates["score"])
    elif "priority" in updates and updates["priority"] is not None:
        expected = expected_priority(lead.score)
        if updates["priority"] != expected:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    f"Cannot set priority '{updates['priority'].value}' when current score is "
                    f"{lead.score} (expected '{expected.value}'). Update score together."
                ),
            )

    for field, value in updates.items():
        setattr(lead, field, value)

    try:
        db.commit()
        db.refresh(lead)
        logger.info(
            "INFO Lead updated: ID=%d score=%d priority=%s status=%s",
            lead.id,
            lead.score,
            lead.priority.value,
            lead.status.value,
        )
        return lead
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("ERROR Database unavailable while updating ID=%d: %s", lead_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database unavailable while updating lead.",
        )

@router.delete("/{lead_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lead with id {lead_id} not found.",
        )

    try:
        db.delete(lead)
        db.commit()
        logger.info("INFO Lead deleted: ID=%d", lead_id)
    except SQLAlchemyError as exc:
        db.rollback()
        logger.error("ERROR Database unavailable while deleting ID=%d: %s", lead_id, exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Database unavailable while deleting lead.",
        )
