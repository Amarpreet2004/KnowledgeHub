"""SQLite persistence for review requests and append-only decision history."""
import json
import sqlite3
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from pathlib import Path
from knowledgehub.config.settings import get_settings


class ReviewStore:
    def __init__(self, db_path: Path | None = None):
        self.db_path = db_path or get_settings().sqlite_database_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialise()

    @contextmanager
    def _connect(self):
        """Commit or roll back each operation, then release the file handle."""
        with closing(sqlite3.connect(self.db_path)) as connection:
            with connection:
                yield connection

    def _initialise(self):
        with self._connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS review_requests (
                request_id TEXT PRIMARY KEY, claim_id TEXT NOT NULL,
                status TEXT NOT NULL, assessment_json TEXT NOT NULL,
                created_at TEXT NOT NULL)""")
            con.execute("""CREATE TABLE IF NOT EXISTS review_events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id TEXT NOT NULL, actor_role TEXT NOT NULL,
                decision TEXT NOT NULL, reason TEXT, created_at TEXT NOT NULL)""")
            con.execute("""CREATE TABLE IF NOT EXISTS claim_assessment_locks (
                claim_id TEXT PRIMARY KEY, request_id TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL)""")

    def claim_states(self):
        """Return saved or in-progress claims without exposing report contents."""
        with self._connect() as con:
            rows = con.execute(
                "SELECT claim_id, request_id, status FROM review_requests ORDER BY created_at ASC"
            ).fetchall()
            locks = con.execute("SELECT claim_id, request_id FROM claim_assessment_locks").fetchall()
        priority = {"assessment_generated": 0, "pending_review": 1, "decision_processing": 2,
                    "reviewer_approved": 3, "reviewer_overridden": 3, "needs_information": 3}
        states = {}
        for claim, request, status in rows:
            if claim not in states or priority.get(status, 0) >= priority.get(states[claim]["status"], 0):
                states[claim] = {"request_id": request, "status": status}
        for claim, request in locks:
            states.setdefault(claim, {"request_id": request, "status": "assessment_running"})
        return states

    def reserve_assessment(self, claim_id: str, request_id: str):
        """Atomically prevent duplicate assessments, including concurrent requests."""
        with self._connect() as con:
            con.execute("BEGIN IMMEDIATE")
            if con.execute("SELECT 1 FROM review_requests WHERE claim_id=?", (claim_id,)).fetchone():
                raise ValueError("This claim already has an assessment.")
            if con.execute("SELECT 1 FROM claim_assessment_locks WHERE claim_id=?", (claim_id,)).fetchone():
                raise ValueError("This claim is already being assessed.")
            if con.execute("SELECT 1 FROM review_requests WHERE request_id=?", (request_id,)).fetchone():
                raise ValueError("This request ID is already in use.")
            try:
                con.execute("INSERT INTO claim_assessment_locks VALUES (?, ?, ?)",
                            (claim_id, request_id, datetime.now(timezone.utc).isoformat()))
            except sqlite3.IntegrityError as exc:
                raise ValueError("This request ID is already in use.") from exc

    def release_assessment(self, claim_id: str, request_id: str):
        with self._connect() as con:
            con.execute("DELETE FROM claim_assessment_locks WHERE claim_id=? AND request_id=?",
                        (claim_id, request_id))

    def get_draft(self, claim_id: str):
        state = self.claim_states().get(claim_id)
        if not state or state["status"] != "assessment_generated":
            return None
        with self._connect() as con:
            row = con.execute(
                "SELECT request_id, assessment_json FROM review_requests "
                "WHERE claim_id=? AND request_id=? AND status='assessment_generated'",
                (claim_id, state["request_id"]),
            ).fetchone()
        if row:
            return {"request_id": row[0], "assessment": json.loads(row[1]), "status": "assessment_generated"}
        return None

    def begin_decision(self, request_id: str):
        """Claim a pending review before resuming its graph."""
        with self._connect() as con:
            con.execute("BEGIN IMMEDIATE")
            row = con.execute("SELECT claim_id, status FROM review_requests WHERE request_id=?",
                              (request_id,)).fetchone()
            if not row or row[1] != "pending_review":
                raise ValueError("This review is no longer pending.")
            if con.execute(
                "SELECT 1 FROM review_requests WHERE claim_id=? AND request_id<>? "
                "AND status IN ('reviewer_approved','reviewer_overridden','needs_information','decision_processing')",
                (row[0], request_id),
            ).fetchone():
                raise ValueError("This claim already has a recorded or active decision.")
            latest = con.execute(
                "SELECT request_id FROM review_requests WHERE claim_id=? AND status='pending_review' "
                "ORDER BY created_at DESC, request_id DESC LIMIT 1", (row[0],)
            ).fetchone()
            if latest[0] != request_id:
                raise ValueError("A newer review exists for this claim.")
            con.execute("UPDATE review_requests SET status='decision_processing' WHERE request_id=?", (request_id,))

    def cancel_decision(self, request_id: str):
        with self._connect() as con:
            con.execute("UPDATE review_requests SET status='pending_review' "
                        "WHERE request_id=? AND status='decision_processing'", (request_id,))

    def reset_workspace(self):
        """Clear local workflow history and checkpoints, keeping source data and vectors."""
        with self._connect() as con:
            con.execute("BEGIN IMMEDIATE")
            if (con.execute("SELECT 1 FROM claim_assessment_locks LIMIT 1").fetchone()
                    or con.execute("SELECT 1 FROM review_requests WHERE status='decision_processing' LIMIT 1").fetchone()):
                raise ValueError("Wait for active assessments or reviews to finish before resetting.")
            existing = {row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            for table in ("review_events", "review_requests", "writes", "checkpoints",
                          "checkpoint_blobs", "checkpoint_writes"):
                if table in existing:
                    con.execute(f'DELETE FROM "{table}"')

    def create_request(
        self,
        request_id: str,
        claim_id: str,
        assessment: dict,
        *,
        status: str = "assessment_generated",
    ):
        with self._connect() as con:
            existing = con.execute(
                "SELECT claim_id, assessment_json FROM review_requests WHERE request_id=?",
                (request_id,),
            ).fetchone()
            if existing:
                # Idempotency is valid only when the same request ID is reused
                # for the same claim. A conflicting payload must not overwrite it.
                if existing[0] != claim_id:
                    raise ValueError("Request ID is already associated with another claim")
                return
            con.execute(
                "INSERT INTO review_requests VALUES (?, ?, ?, ?, ?)",
                (request_id, claim_id, status, json.dumps(assessment, default=str), datetime.now(timezone.utc).isoformat()),
            )

    def submit_for_review(self, request_id: str, claim_id: str):
        """Move a generated assessment into the reviewer queue exactly once."""
        with self._connect() as con:
            con.execute("BEGIN IMMEDIATE")
            row = con.execute(
                "SELECT status FROM review_requests WHERE request_id=? AND claim_id=?",
                (request_id, claim_id),
            ).fetchone()
            if not row:
                raise ValueError("Generated assessment was not found")
            current_status = row[0]
            if current_status == "pending_review":
                return current_status
            if current_status != "assessment_generated":
                raise ValueError("Only a newly generated assessment can be sent for review")
            if con.execute(
                "SELECT 1 FROM review_requests WHERE claim_id=? AND request_id<>? "
                "AND status IN ('pending_review','decision_processing','reviewer_approved',"
                "'reviewer_overridden','needs_information')", (claim_id, request_id)
            ).fetchone():
                raise ValueError("This claim already has a review in progress or a recorded decision.")
            con.execute(
                "UPDATE review_requests SET status='pending_review' WHERE request_id=?",
                (request_id,),
            )
        return "pending_review"

    def list_pending_requests(self):
        """Return outstanding reviewer requests, including their saved assessment."""
        with self._connect() as con:
            rows = con.execute(
                "SELECT request_id, claim_id, status, assessment_json, created_at "
                "FROM review_requests r WHERE status='pending_review' "
                "AND NOT EXISTS (SELECT 1 FROM review_requests x WHERE x.claim_id=r.claim_id "
                "AND x.status IN ('reviewer_approved','reviewer_overridden','needs_information','decision_processing')) "
                "AND r.request_id=(SELECT y.request_id FROM review_requests y WHERE y.claim_id=r.claim_id "
                "AND y.status='pending_review' ORDER BY y.created_at DESC, y.request_id DESC LIMIT 1) "
                "ORDER BY created_at ASC"
            ).fetchall()
        return [
            {
                "request_id": request_id,
                "claim_id": claim_id,
                "status": status,
                "assessment": json.loads(assessment_json),
                "created_at": created_at,
            }
            for request_id, claim_id, status, assessment_json, created_at in rows
        ]

    def list_workflow_tracking(self):
        """Return generated assessments and their review-event history."""
        with self._connect() as con:
            rows = con.execute(
                "SELECT request_id, claim_id, status, assessment_json, created_at "
                "FROM review_requests ORDER BY created_at DESC"
            ).fetchall()
            event_rows = con.execute(
                "SELECT request_id, actor_role, decision, reason, created_at "
                "FROM review_events ORDER BY created_at ASC, event_id ASC"
            ).fetchall()

        events_by_request = {}
        for request_id, actor_role, decision, reason, created_at in event_rows:
            events_by_request.setdefault(request_id, []).append(
                {
                    "actor_role": actor_role,
                    "decision": decision,
                    "reason": reason,
                    "created_at": created_at,
                }
            )

        return [
            {
                "request_id": request_id,
                "claim_id": claim_id,
                "status": status,
                "assessment": json.loads(assessment_json),
                "created_at": created_at,
                "review_events": events_by_request.get(request_id, []),
            }
            for request_id, claim_id, status, assessment_json, created_at in rows
        ]

    def record_decision(self, request_id: str, actor_role: str, decision: str, reason: str | None = None):
        if actor_role != "claims_reviewer":
            raise PermissionError("Only claims reviewers may record review decisions")
        if decision not in {"approve", "override", "request_more_information"}:
            raise ValueError("Unsupported reviewer decision")
        if decision == "override" and not (reason and reason.strip()):
            raise ValueError("An override requires a reason")
        with self._connect() as con:
            exists = con.execute(
                "SELECT status FROM review_requests WHERE request_id=?", (request_id,)
            ).fetchone()
            if not exists:
                raise ValueError("Review request does not exist")
            if exists[0] not in {"pending_review", "decision_processing"}:
                raise ValueError("Review request is no longer pending")
            con.execute(
                "INSERT INTO review_events(request_id, actor_role, decision, reason, created_at) VALUES (?, ?, ?, ?, ?)",
                (request_id, actor_role, decision, reason, datetime.now(timezone.utc).isoformat()),
            )
            new_status = {
                "approve": "reviewer_approved",
                "override": "reviewer_overridden",
                "request_more_information": "needs_information",
            }[decision]
            con.execute(
                "UPDATE review_requests SET status=? WHERE request_id=?",
                (new_status, request_id),
            )
