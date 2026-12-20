# ============================================================
# MEMBER 3 — COMPLETE SQLITE DATABASE
# ============================================================

import json
import sqlite3

from contextlib import contextmanager

from datetime import datetime, timezone

from pathlib import Path

from uuid import uuid4


BASE_DIR = Path(__file__).resolve().parent

DATABASE_NAME = BASE_DIR / "linklens.db"


# ============================================================
# DATABASE TIME
# MEMBER 3
# ============================================================

def get_current_time():

    return datetime.now(
        timezone.utc
    ).isoformat()


# ============================================================
# DATABASE CONNECTION
# MEMBER 3
# ============================================================

# FIX (Member 3): the original returned a raw sqlite3 connection.
# "with connection:" only commits - it never closes - so every request
# leaked a connection and could lock linklens.db (especially on Windows).
# This context manager commits, rolls back on error AND always closes.

@contextmanager
def get_connection():

    connection = sqlite3.connect(
        DATABASE_NAME,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    try:

        yield connection

        connection.commit()

    except Exception:

        connection.rollback()

        raise

    finally:

        connection.close()


# ============================================================
# INITIALIZE DATABASE
# MEMBER 3
# ============================================================

def initialize_database():

    with get_connection() as conn:

        conn.executescript("""

            CREATE TABLE IF NOT EXISTS analyses (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                user_input TEXT NOT NULL,

                risk_score INTEGER NOT NULL,

                risk_level TEXT NOT NULL,

                warnings TEXT NOT NULL,

                matched_signals TEXT NOT NULL DEFAULT '[]',

                ai_explanation TEXT,

                ai_recommendations TEXT,

                created_at TEXT NOT NULL

            );


            CREATE TABLE IF NOT EXISTS conversations (

                conversation_id TEXT PRIMARY KEY,

                title TEXT NOT NULL DEFAULT 'New conversation',

                created_at TEXT NOT NULL,

                updated_at TEXT NOT NULL

            );


            CREATE TABLE IF NOT EXISTS chat_messages (

                message_id INTEGER PRIMARY KEY AUTOINCREMENT,

                conversation_id TEXT NOT NULL,

                role TEXT NOT NULL
                    CHECK(role IN ('user', 'assistant')),

                content TEXT NOT NULL,

                created_at TEXT NOT NULL,

                FOREIGN KEY(conversation_id)
                    REFERENCES conversations(conversation_id)
                    ON DELETE CASCADE

            );


            CREATE INDEX IF NOT EXISTS idx_analyses_created

            ON analyses(created_at DESC);


            CREATE INDEX IF NOT EXISTS idx_messages_conversation

            ON chat_messages(conversation_id, message_id);

        """)

        # Upgrade original LinkLens database if necessary

        columns = {
            row[1]
            for row in conn.execute(
                "PRAGMA table_info(analyses)"
            ).fetchall()
        }

        migrations = {

            "matched_signals":
                "ALTER TABLE analyses ADD COLUMN matched_signals TEXT NOT NULL DEFAULT '[]'",

            "ai_explanation":
                "ALTER TABLE analyses ADD COLUMN ai_explanation TEXT",

            "ai_recommendations":
                "ALTER TABLE analyses ADD COLUMN ai_recommendations TEXT"

        }

        for column, sql in migrations.items():

            if column not in columns:

                conn.execute(sql)


# ============================================================
# SAVE SCAN
# MEMBER 3
# ============================================================

def save_analysis(
    user_input,
    result,
    ai_data=None
):

    ai_data = ai_data or {}

    with get_connection() as conn:

        cursor = conn.execute("""

            INSERT INTO analyses (

                user_input,

                risk_score,

                risk_level,

                warnings,

                matched_signals,

                ai_explanation,

                ai_recommendations,

                created_at

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?)

        """, (

            user_input,

            int(result["risk_score"]),

            result["risk_level"],

            json.dumps(
                result.get("warnings", [])
            ),

            json.dumps(
                result.get("matched_signals", [])
            ),

            ai_data.get("explanation"),

            json.dumps(
                ai_data.get("recommendations", [])
            ),

            get_current_time()

        ))

        return int(cursor.lastrowid)


# ============================================================
# RETRIEVE SCAN HISTORY
# MEMBER 3
# ============================================================

def get_analysis_history(limit=50):

    limit = max(
        1,
        min(int(limit), 200)
    )

    with get_connection() as conn:

        rows = conn.execute("""

            SELECT *

            FROM analyses

            ORDER BY id DESC

            LIMIT ?

        """, (limit,)).fetchall()

    history = []

    for row in rows:

        history.append({

            "id": row["id"],

            "user_input": row["user_input"],

            "risk_score": row["risk_score"],

            "risk_level": row["risk_level"],

            "warnings": json.loads(
                row["warnings"] or "[]"
            ),

            "matched_signals": json.loads(
                row["matched_signals"] or "[]"
            ),

            "ai_explanation": row["ai_explanation"],

            "ai_recommendations": json.loads(
                row["ai_recommendations"] or "[]"
            ),

            "created_at": row["created_at"]

        })

    return history


# ============================================================
# DELETE SCAN
# MEMBER 3
# ============================================================

def delete_analysis(analysis_id):

    with get_connection() as conn:

        cursor = conn.execute(
            "DELETE FROM analyses WHERE id = ?",
            (analysis_id,)
        )

        return cursor.rowcount > 0


# ============================================================
# CREATE CHAT CONVERSATION
# MEMBER 3
# ============================================================

def create_conversation(
    title="New conversation"
):

    conversation_id = str(uuid4())

    now = get_current_time()

    with get_connection() as conn:

        conn.execute("""

            INSERT INTO conversations (

                conversation_id,

                title,

                created_at,

                updated_at

            )

            VALUES (?, ?, ?, ?)

        """, (

            conversation_id,

            title[:80] or "New conversation",

            now,

            now

        ))

    return conversation_id


# ============================================================
# CHECK CONVERSATION
# MEMBER 3
# ============================================================

def conversation_exists(conversation_id):

    with get_connection() as conn:

        result = conn.execute("""

            SELECT 1

            FROM conversations

            WHERE conversation_id = ?

        """, (conversation_id,)).fetchone()

        return result is not None


# ============================================================
# SAVE CHAT MESSAGE
# MEMBER 3
# ============================================================

def save_chat_message(
    conversation_id,
    role,
    content
):

    if role not in {
        "user",
        "assistant"
    }:

        raise ValueError(
            "Invalid chat role."
        )

    now = get_current_time()

    with get_connection() as conn:

        cursor = conn.execute("""

            INSERT INTO chat_messages (

                conversation_id,

                role,

                content,

                created_at

            )

            VALUES (?, ?, ?, ?)

        """, (

            conversation_id,

            role,

            content,

            now

        ))

        conn.execute("""

            UPDATE conversations

            SET updated_at = ?

            WHERE conversation_id = ?

        """, (

            now,

            conversation_id

        ))

        return int(cursor.lastrowid)


# ============================================================
# RETRIEVE CHAT MESSAGES
# MEMBER 3
# ============================================================

def get_chat_messages(
    conversation_id,
    limit=40
):

    limit = max(
        1,
        min(int(limit), 100)
    )

    with get_connection() as conn:

        rows = conn.execute("""

            SELECT

                message_id,

                role,

                content,

                created_at

            FROM chat_messages

            WHERE conversation_id = ?

            ORDER BY message_id DESC

            LIMIT ?

        """, (

            conversation_id,

            limit

        )).fetchall()

    return [
        dict(row)
        for row in reversed(rows)
    ]


# ============================================================
# RETRIEVE ALL CONVERSATIONS
# MEMBER 3
# ============================================================

def get_conversations():

    with get_connection() as conn:

        rows = conn.execute("""

            SELECT

                c.conversation_id,

                c.title,

                c.created_at,

                c.updated_at,

                COUNT(m.message_id) AS message_count

            FROM conversations c

            LEFT JOIN chat_messages m

            USING(conversation_id)

            GROUP BY c.conversation_id

            ORDER BY c.updated_at DESC

            LIMIT 50

        """).fetchall()

    return [
        dict(row)
        for row in rows
    ]


# ============================================================
# DELETE CONVERSATION
# MEMBER 3
# ============================================================

def delete_conversation(conversation_id):

    with get_connection() as conn:

        cursor = conn.execute("""

            DELETE FROM conversations

            WHERE conversation_id = ?

        """, (conversation_id,))

        return cursor.rowcount > 0


# ============================================================
# ANALYTICS
# MEMBER 3
# ============================================================

def get_analytics():

    with get_connection() as conn:

        total_scans = conn.execute("""

            SELECT COUNT(*)

            FROM analyses

        """).fetchone()[0]


        levels = conn.execute("""

            SELECT

                risk_level,

                COUNT(*) AS count

            FROM analyses

            GROUP BY risk_level

        """).fetchall()


        total_chats = conn.execute("""

            SELECT COUNT(*)

            FROM conversations

        """).fetchone()[0]


    return {

        "total_scans": total_scans,

        "risk_breakdown": {

            row["risk_level"]: row["count"]

            for row in levels

        },

        "total_conversations": total_chats

    }


# ============================================================
# RETRIEVE ONE SCAN (used by the chatbot for scan context)
# MEMBER 3
# FIX: the old chatbot only searched the latest 200 scans, so
# context for an older scan was silently missing.
# ============================================================

def get_analysis(analysis_id):

    with get_connection() as conn:

        row = conn.execute("""

            SELECT *

            FROM analyses

            WHERE id = ?

        """, (analysis_id,)).fetchone()

    if row is None:

        return None

    return {

        "id": row["id"],

        "user_input": row["user_input"],

        "risk_score": row["risk_score"],

        "risk_level": row["risk_level"],

        "warnings": json.loads(
            row["warnings"] or "[]"
        ),

        "matched_signals": json.loads(
            row["matched_signals"] or "[]"
        ),

        "ai_explanation": row["ai_explanation"],

        "ai_recommendations": json.loads(
            row["ai_recommendations"] or "[]"
        ),

        "created_at": row["created_at"]

    }