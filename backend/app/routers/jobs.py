from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.agents.base import AgentContext
from app.agents.quiz_agent import QuizAgent
from app.config import Settings, get_settings
from app.core.dependencies import get_current_active_user
from app.database import get_session
from app.models.job import SavedJob
from app.models.learning import LearningProgress, QuizScore
from app.models.user import User
from app.schemas.jobs import (
    EligibilityCheckRequest,
    JobQuizRequest,
    QuizScoreCreate,
    QuizScoreResponse,
    SavedJobCreate,
    SavedJobResponse,
)
from app.services.llm_service import LLMService
from app.tools.govt_job_tools import (
    OFFICIAL_GOVT_PORTALS,
    check_basic_eligibility,
    check_deadline_status,
)

router = APIRouter(prefix="/jobs", tags=["Government Jobs & Quiz"])


@router.get("/portals")
def get_official_portals() -> dict[str, list[dict[str, str]]]:
    """Return verified official Bangladesh Government Job portals."""
    return {"official_portals": OFFICIAL_GOVT_PORTALS}


@router.post("/eligibility-check")
def check_job_eligibility(payload: EligibilityCheckRequest) -> dict[str, object]:
    """Check baseline education and age eligibility for Grade 16-20 / SSC / HSC / Diploma jobs."""
    return check_basic_eligibility(
        user_education=payload.user_education,
        required_education=payload.required_education,
        age=payload.age,
        max_age_limit=payload.max_age_limit,
    )


@router.post("/save", response_model=SavedJobResponse, status_code=status.HTTP_201_CREATED)
def save_job_circular(
    payload: SavedJobCreate,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> SavedJobResponse:
    """Save a verified government job circular to the current user's bookmarks."""
    job = SavedJob(
        user_id=current_user.id,  # type: ignore[arg-type]
        title=payload.title.strip(),
        organization=payload.organization.strip(),
        grade_range=payload.grade_range,
        education_required=payload.education_required,
        deadline=payload.deadline,
        published_date=payload.published_date,
        source_url=str(payload.source_url),
        notes=payload.notes,
    )
    session.add(job)
    session.commit()
    session.refresh(job)

    return SavedJobResponse(
        id=job.id,  # type: ignore[arg-type]
        title=job.title,
        organization=job.organization,
        grade_range=job.grade_range,
        education_required=job.education_required,
        deadline=job.deadline,
        published_date=job.published_date,
        source_url=job.source_url,
        notes=job.notes,
        deadline_status=check_deadline_status(job.deadline) if job.deadline else None,
        created_at=job.created_at,
    )


@router.get("/saved", response_model=list[SavedJobResponse])
def list_saved_jobs(
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> list[SavedJobResponse]:
    """List all saved government job circulars for the authenticated user."""
    jobs = session.exec(
        select(SavedJob).where(SavedJob.user_id == current_user.id).order_by(SavedJob.created_at.desc())  # type: ignore[union-attr]
    ).all()
    return [
        SavedJobResponse(
            id=job.id,  # type: ignore[arg-type]
            title=job.title,
            organization=job.organization,
            grade_range=job.grade_range,
            education_required=job.education_required,
            deadline=job.deadline,
            published_date=job.published_date,
            source_url=job.source_url,
            notes=job.notes,
            deadline_status=check_deadline_status(job.deadline) if job.deadline else None,
            created_at=job.created_at,
        )
        for job in jobs
    ]


@router.delete("/saved/{job_id}", status_code=status.HTTP_200_OK)
def delete_saved_job(
    job_id: int,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> dict[str, str]:
    """Delete a saved job circular belonging to the authenticated user."""
    job = session.exec(
        select(SavedJob).where(SavedJob.id == job_id, SavedJob.user_id == current_user.id)
    ).first()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Saved job not found.")
    session.delete(job)
    session.commit()
    return {"message": "Saved job deleted successfully."}


@router.post("/quiz/generate")
def generate_job_quiz(
    payload: JobQuizRequest,
    settings: Settings = Depends(get_settings),
) -> dict[str, str]:
    """Generate Grade 16-20 / SSC / HSC / Diploma level MCQs with answers and explanations."""
    prompt = (
        f"Generate {payload.num_questions} multiple-choice questions (MCQs) on '{payload.subject}' "
        f"for Bangladesh Government Job preparation (SSC, HSC, Diploma, Grade 16-20 level). "
        f"Include 4 options (A, B, C, D), the correct answer, and a short explanation for each."
    )
    quiz_agent = QuizAgent()
    llm_service = LLMService(settings)
    try:
        result = quiz_agent.run(
            AgentContext(message=prompt, language=payload.language, provider=payload.provider),
            llm_service,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    return {
        "subject": payload.subject,
        "quiz": result.reply,
        "provider_used": result.provider_used,
        "model_used": result.model_used,
    }


@router.post("/quiz/score", response_model=QuizScoreResponse, status_code=status.HTTP_201_CREATED)
def submit_quiz_score(
    payload: QuizScoreCreate,
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> QuizScoreResponse:
    """Save quiz score and update user's learning progress."""
    if payload.correct_answers > payload.total_questions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="correct_answers cannot exceed total_questions.",
        )

    percentage = round((payload.correct_answers / payload.total_questions) * 100, 2)
    score = QuizScore(
        user_id=current_user.id,  # type: ignore[arg-type]
        subject=payload.subject,
        topic=payload.topic,
        total_questions=payload.total_questions,
        correct_answers=payload.correct_answers,
        score_percentage=percentage,
    )
    session.add(score)

    # Update or create LearningProgress record for this subject
    track = "coding" if payload.subject == "Coding" else "govt_job"
    progress = session.exec(
        select(LearningProgress).where(
            LearningProgress.user_id == current_user.id,
            LearningProgress.track == track,
            LearningProgress.topic == payload.subject,
        )
    ).first()
    if progress:
        progress.completion_percentage = max(progress.completion_percentage, int(percentage))
        progress.status = "completed" if progress.completion_percentage >= 80 else "in_progress"
    else:
        progress = LearningProgress(
            user_id=current_user.id,  # type: ignore[arg-type]
            track=track,
            topic=payload.subject,
            completion_percentage=int(percentage),
            status="completed" if percentage >= 80 else "in_progress",
        )
        session.add(progress)

    session.commit()
    session.refresh(score)

    return QuizScoreResponse(
        id=score.id,  # type: ignore[arg-type]
        subject=score.subject,
        topic=score.topic,
        total_questions=score.total_questions,
        correct_answers=score.correct_answers,
        score_percentage=score.score_percentage,
        created_at=score.created_at,
    )


@router.get("/quiz/scores", response_model=list[QuizScoreResponse])
def get_my_quiz_scores(
    current_user: User = Depends(get_current_active_user),
    session: Session = Depends(get_session),
) -> list[QuizScoreResponse]:
    """Retrieve the authenticated user's quiz scores."""
    scores = session.exec(
        select(QuizScore).where(QuizScore.user_id == current_user.id).order_by(QuizScore.created_at.desc())  # type: ignore[union-attr]
    ).all()
    return [
        QuizScoreResponse(
            id=s.id,  # type: ignore[arg-type]
            subject=s.subject,
            topic=s.topic,
            total_questions=s.total_questions,
            correct_answers=s.correct_answers,
            score_percentage=s.score_percentage,
            created_at=s.created_at,
        )
        for s in scores
    ]
