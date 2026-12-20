"""FastAPI application exposing internal KnowledgeHub capabilities.

Security boundary: X-Authenticated-Role and X-Authenticated-User-ID must be
injected by a trusted authentication gateway that strips client-supplied
headers of the same names. Do not expose this service directly to untrusted
networks without integrating the organisation's identity provider.
"""
import json
from pathlib import Path
from uuid import uuid4
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from knowledgehub.config.settings import get_settings
from pydantic import BaseModel, Field
from knowledgehub.tools.claims_tools import ClaimsTools
from knowledgehub.retrieval.rag import RAGService
from knowledgehub.agents.workflow import run_assessment, resume_assessment
from knowledgehub.agents.streaming import stream_assessment
from knowledgehub.infrastructure.sqlite_store import ReviewStore
from knowledgehub.infrastructure.chat_memory import chat_history
from knowledgehub.core.exceptions import KnowledgeHubError
from knowledgehub.core.local_auth import (
    COOKIE_NAME, SESSION_SECONDS, authenticate, revoke_session, session_identity,
)
from knowledgehub.domain.models import ReviewerDecision as ReviewerDecisionModel

app = FastAPI(
    title="Claims Assessment", version="1.0.0",
    description="Internal preliminary claims assessment assistant",
)

WORKSPACE_FILES = Path(__file__).resolve().parents[1] / "web"
WORKSPACE_REVISION = 5
app.mount("/workspace-assets", StaticFiles(directory=WORKSPACE_FILES, check_dir=False), name="workspace-assets")


@app.get("/", include_in_schema=False)
def workspace_home():
    return FileResponse(WORKSPACE_FILES / "index.html")


@app.middleware("http")
async def authenticate_workspace(request: Request, call_next):
    path = request.url.path
    public = path in {"/", "/health", "/auth/login", "/auth/logout", "/docs", "/openapi.json"} or path.startswith("/workspace-assets/")
    if local_workspace_enabled():
        if request.method not in {"GET", "HEAD", "OPTIONS"}:
            origin = request.headers.get("origin")
            if origin and origin != f"{request.url.scheme}://{request.url.netloc}":
                return JSONResponse({"detail": "Cross-origin requests are not allowed."}, status_code=403)
        if not public:
            identity = session_identity(request.cookies.get(COOKIE_NAME))
            if not identity:
                return JSONResponse({"detail": "Please sign in to continue."}, status_code=401)
            # Local identity comes only from the session, even if a client sends headers.
            headers = [(key, value) for key, value in request.scope["headers"]
                       if key.lower() not in {b"x-authenticated-role", b"x-authenticated-user-id"}]
            headers.extend([(b"x-authenticated-role", identity["role"].encode()),
                            (b"x-authenticated-user-id", identity["username"].encode())])
            request.scope["headers"] = headers
    elif not public:
        role = request.headers.get("x-authenticated-role")
        user = request.headers.get("x-authenticated-user-id")
        if role not in {"claims_officer", "claims_reviewer"} or not user:
            return JSONResponse({"detail": "Trusted gateway identity required."}, status_code=403)
    response = await call_next(request)
    if path in {"/", "/workspace/context"} or path.startswith("/workspace-assets/"):
        # The login screen and API must stay in sync after a server update.
        response.headers["Cache-Control"] = "no-store"
    return response


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=256)


@app.post("/auth/login")
def login(payload: LoginRequest, request: Request):
    if not local_workspace_enabled():
        raise HTTPException(status_code=403, detail="Sign in through the trusted gateway.")
    try:
        result = authenticate(payload.username.strip().lower(), payload.password,
                              request.client.host if request.client else "local")
    except ValueError as exc:
        raise HTTPException(status_code=429, detail=str(exc))
    if not result:
        raise HTTPException(status_code=401, detail="Incorrect username or password.")
    token, identity = result
    revoke_session(request.cookies.get(COOKIE_NAME))
    response = JSONResponse(identity)
    response.set_cookie(COOKIE_NAME, token, max_age=SESSION_SECONDS, httponly=True,
                        samesite="strict", secure=request.url.scheme == "https", path="/")
    response.headers["Cache-Control"] = "no-store"
    return response


@app.post("/auth/logout")
def logout(request: Request):
    if not local_workspace_enabled():
        raise HTTPException(status_code=403, detail="Sign out through the trusted gateway.")
    revoke_session(request.cookies.get(COOKIE_NAME))
    response = JSONResponse({"signed_out": True})
    response.delete_cookie(COOKIE_NAME, path="/", samesite="strict")
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/workspace/context")
def workspace_context(
    x_authenticated_role: str | None = Header(default=None),
    x_authenticated_user_id: str | None = Header(default=None),
):
    """Describe the UI mode. Production identity must come from a trusted gateway."""
    require_role(x_authenticated_role)
    return {"local": local_workspace_enabled(), "role": x_authenticated_role,
            "username": x_authenticated_user_id, "revision": WORKSPACE_REVISION}


class ReviewerDecisionRequest(BaseModel):
    decision: str
    reason: str | None = None


class ChatRequest(BaseModel):
    session_id: str = Field(min_length=8, max_length=100)
    question: str = Field(min_length=1, max_length=2000)


class ClearChatRequest(BaseModel):
    session_id: str = Field(min_length=8, max_length=100)


class ResetWorkspaceRequest(BaseModel):
    confirmation: str


def require_officer(role):
    if require_role(role) != "claims_officer":
        raise HTTPException(status_code=403, detail="Claims officer role required")


def require_reviewer(role):
    if require_role(role) != "claims_reviewer":
        raise HTTPException(status_code=403, detail="Claims reviewer role required")


def checked_claim(claim_id):
    try:
        return ClaimsTools().get_claim_details(claim_id).model_dump(mode="json")
    except KnowledgeHubError as exc:
        raise HTTPException(status_code=404, detail=exc.to_dict())


def local_workspace_enabled():
    settings = get_settings()
    return settings.environment in {"local", "development", "test"} and settings.claims_env in {
        "local", "development", "test"
    }


def require_role(role: str | None):
    if role not in {"claims_officer", "claims_reviewer"}:
        raise HTTPException(status_code=403, detail="Authenticated internal role required")
    return role


@app.get("/health")
def health():
    return {"status": "ok", "service": "Claims Assessment"}


@app.get("/claims/available")
def available_claims(x_authenticated_role: str | None = Header(default=None)):
    require_officer(x_authenticated_role)
    states = ReviewStore().claim_states()
    return [
        {"claim_id": c.claim_id, "policy_number": c.policy_number, "damage_type": c.damage_type}
        for c in ClaimsTools().repository.claims() if c.claim_id not in states
    ]


@app.get("/claims/drafts")
def officer_drafts(x_authenticated_role: str | None = Header(default=None)):
    require_officer(x_authenticated_role)
    return [
        {"claim_id": claim, "request_id": state["request_id"]}
        for claim, state in ReviewStore().claim_states().items()
        if state["status"] == "assessment_generated"
    ]


@app.get("/claims/{claim_id}/draft")
def officer_draft(claim_id: str, x_authenticated_role: str | None = Header(default=None)):
    require_officer(x_authenticated_role)
    draft = ReviewStore().get_draft(claim_id)
    if not draft:
        raise HTTPException(status_code=409, detail="No editable handoff draft is available.")
    return {"claim": checked_claim(claim_id), "draft": draft}


@app.post("/workspace/reset")
def reset_workspace(
    payload: ResetWorkspaceRequest,
    x_authenticated_role: str | None = Header(default=None),
    x_authenticated_user_id: str = Header(...),
):
    require_reviewer(x_authenticated_role)
    if not local_workspace_enabled():
        raise HTTPException(status_code=403, detail="Reset is available in local mode only.")
    if payload.confirmation != "RESET":
        raise HTTPException(status_code=400, detail="Type RESET to confirm.")
    try:
        ReviewStore().reset_workspace()
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    return {"reset": True}


@app.post("/chat")
def chat(
    payload: ChatRequest,
    x_authenticated_role: str | None = Header(default=None),
    x_authenticated_user_id: str = Header(...),
):
    require_officer(x_authenticated_role)
    role = x_authenticated_role
    history = chat_history.get(x_authenticated_user_id, role, payload.session_id)
    try:
        result = RAGService().answer(
            payload.question,
            role=role,
            conversation_history=history,
        )
        chat_history.add_exchange(
            x_authenticated_user_id,
            role,
            payload.session_id,
            payload.question,
            result["answer"],
        )
        return {"session_id": payload.session_id, **result}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except KnowledgeHubError as exc:
        raise HTTPException(status_code=503, detail=exc.to_dict())
    except Exception:
        raise HTTPException(status_code=503, detail="Chat response could not be generated")


@app.post("/chat/clear")
def clear_chat(
    payload: ClearChatRequest,
    x_authenticated_role: str | None = Header(default=None),
    x_authenticated_user_id: str = Header(...),
):
    require_officer(x_authenticated_role)
    role = x_authenticated_role
    chat_history.clear(x_authenticated_user_id, role, payload.session_id)
    return {"session_id": payload.session_id, "cleared": True}


@app.get("/claims/{claim_id}")
def claim_details(claim_id: str, x_authenticated_role: str | None = Header(default=None)):
    require_officer(x_authenticated_role)
    claim = checked_claim(claim_id)
    if claim_id in ReviewStore().claim_states():
        raise HTTPException(status_code=409, detail="This claim already has an assessment. Use workflow tracking or the draft list.")
    return claim


@app.post("/claims/{claim_id}/assessment")
def assess_claim(
    claim_id: str,
    x_authenticated_role: str | None = Header(default=None),
    x_request_id: str | None = Header(default=None),
):
    require_officer(x_authenticated_role)
    checked_claim(claim_id)
    request_id = x_request_id or str(uuid4())
    store = ReviewStore()
    try:
        store.reserve_assessment(claim_id, request_id)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    try:
        result = run_assessment(claim_id, role="claims_officer", thread_id=request_id)
        store.create_request(
            request_id, claim_id, result, status="assessment_generated"
        )
        return {
            "request_id": request_id,
            "assessment": result,
            "status": "assessment_generated",
            "human_review_required": True,
        }
    except Exception:
        # Do not expose stack traces, prompts, retrieved text or internal details.
        raise HTTPException(status_code=500, detail="Assessment workflow could not be completed")
    finally:
        store.release_assessment(claim_id, request_id)


@app.post("/claims/{claim_id}/assessment/{request_id}/send-for-review")
def send_assessment_for_review(
    claim_id: str,
    request_id: str,
    x_authenticated_role: str | None = Header(default=None),
):
    role = require_role(x_authenticated_role)
    if role != "claims_officer":
        raise HTTPException(status_code=403, detail="Claims officer role required")
    try:
        status = ReviewStore().submit_for_review(request_id, claim_id)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    return {"request_id": request_id, "claim_id": claim_id, "status": status}


@app.post("/claims/{claim_id}/assessment/stream")
def stream_claim_assessment(claim_id: str, x_authenticated_role: str | None = Header(default=None)):
    require_officer(x_authenticated_role)
    checked_claim(claim_id)
    store = ReviewStore()
    request_id = str(uuid4())
    try:
        store.reserve_assessment(claim_id, request_id)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc))

    def event_stream():
        try:
            def save(result):
                store.create_request(request_id, claim_id, result, status="assessment_generated")
            for event in stream_assessment(claim_id, role="claims_officer",
                                           thread_id=request_id, on_complete=save):
                yield f"data: {json.dumps(event)}\n\n"
        except Exception:
            yield f"data: {json.dumps({'event': 'failed', 'message': 'Assessment workflow failed'})}\n\n"
        finally:
            store.release_assessment(claim_id, request_id)

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@app.get("/reviews/pending")
def pending_review_requests(x_authenticated_role: str | None = Header(default=None)):
    role = require_role(x_authenticated_role)
    if role != "claims_reviewer":
        raise HTTPException(status_code=403, detail="Claims reviewer role required")
    return ReviewStore().list_pending_requests()


@app.get("/workflow/tracking")
def workflow_tracking(x_authenticated_role: str | None = Header(default=None)):
    """List generated assessments and reviewer decisions for tracking."""
    require_reviewer(x_authenticated_role)
    return ReviewStore().list_workflow_tracking()


@app.post("/reviews/{request_id}/decision")
def record_review_decision(
    request_id: str,
    payload: ReviewerDecisionRequest,
    x_authenticated_role: str | None = Header(default=None),
):
    role = require_role(x_authenticated_role)
    if role != "claims_reviewer":
        raise HTTPException(status_code=403, detail="Claims reviewer role required")
    store = ReviewStore()
    started = False
    try:
        decision = ReviewerDecisionModel(
            decision=payload.decision,
            reason=payload.reason,
        )
        store.begin_decision(request_id)
        started = True
        # Resume the same LangGraph thread that was paused at human_review.
        resumed_state = resume_assessment(
            request_id,
            decision,
            role=role,
        )
        store.record_decision(
            request_id, role, payload.decision, payload.reason
        )
        return {
            "request_id": request_id,
            "decision_recorded": True,
            "workflow_state": resumed_state,
        }
    except (ValueError, PermissionError) as exc:
        if started:
            store.cancel_decision(request_id)
        raise HTTPException(status_code=409 if not started else 400, detail=str(exc))
    except Exception:
        if started:
            store.cancel_decision(request_id)
        raise HTTPException(status_code=500, detail="Review could not be completed.")
