from __future__ import annotations

import json
import os
import sqlite3
from copy import deepcopy
from datetime import datetime, timezone
from uuid import uuid4

from backend.app.state import MedicalState

# Put the database in the same directory as this file or parent to persist it
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "consultations.db")


class ConsultationStore:
    """Persistent store for academic consultations using SQLite."""

    def __init__(self) -> None:
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS consultations (
                    consultation_id TEXT PRIMARY KEY,
                    created_at TEXT,
                    patient_name TEXT,
                    status TEXT,
                    urgency_level TEXT,
                    state_json TEXT
                )
                """
            )
            conn.commit()

    def create(self, patient_name: str, patient_age: str, patient_context: str) -> MedicalState:
        consultation_id = str(uuid4())
        created_at = datetime.now(timezone.utc).isoformat()
        
        state: MedicalState = {
            "consultation_id": consultation_id,
            "created_at": created_at,
            "patient_name": patient_name,
            "patient_age": patient_age,
            "patient_context": patient_context,
            "patient_answers": [],
            "question_count": 0,
            "review_status": "pending",
            "status": "created",
        }
        
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO consultations (consultation_id, created_at, patient_name, status, urgency_level, state_json)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    consultation_id,
                    created_at,
                    patient_name,
                    "created",
                    "routine",
                    json.dumps(state),
                ),
            )
            conn.commit()
            
        return state

    def get(self, consultation_id: str) -> MedicalState | None:
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT state_json FROM consultations WHERE consultation_id = ?",
                (consultation_id,),
            ).fetchone()
            
            if row:
                try:
                    return json.loads(row["state_json"])
                except Exception:
                    return None
            return None

    def save(self, state: MedicalState) -> MedicalState:
        consultation_id = state["consultation_id"]
        created_at = state.get("created_at") or datetime.now(timezone.utc).isoformat()
        patient_name = state.get("patient_name", "Non renseigné")
        status = state.get("status", "unknown")
        urgency_level = state.get("urgency_level", "routine")
        
        # Make a deepcopy to avoid mutating state outside
        saved_state = deepcopy(state)
        
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO consultations (consultation_id, created_at, patient_name, status, urgency_level, state_json)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(consultation_id) DO UPDATE SET
                    status = excluded.status,
                    urgency_level = excluded.urgency_level,
                    state_json = excluded.state_json
                """,
                (
                    consultation_id,
                    created_at,
                    patient_name,
                    status,
                    urgency_level,
                    json.dumps(saved_state),
                ),
            )
            conn.commit()
            
        return saved_state

    def list(self) -> list[MedicalState]:
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT state_json FROM consultations ORDER BY created_at DESC"
            ).fetchall()
            
            results = []
            for row in rows:
                try:
                    results.append(json.loads(row["state_json"]))
                except Exception:
                    pass
            return results


store = ConsultationStore()
