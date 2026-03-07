import sqlite3
import uuid
import os
from datetime import datetime
from src.utils import setup_logger

logger = setup_logger()

DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
DB_PATH = os.path.join(DB_DIR, "conversations.db")


def _get_connection():
    """Get a connection to the SQLite database, creating tables if needed."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    _create_tables(conn)
    return conn


def _create_tables(conn):
    """Create database tables if they don't exist."""
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS conversation_files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id TEXT NOT NULL,
            file_name TEXT NOT NULL,
            collection_name TEXT NOT NULL,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        );
    """)
    conn.commit()


def create_conversation(title="New Chat"):
    """Create a new conversation and return its ID."""
    conn = _get_connection()
    try:
        conv_id = str(uuid.uuid4())
        now = datetime.now().isoformat()
        conn.execute(
            "INSERT INTO conversations (id, title, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (conv_id, title, now, now)
        )
        conn.commit()
        logger.info(f"New conversation created: {conv_id}")
        return conv_id
    finally:
        conn.close()


def update_conversation_title(conversation_id, title):
    """Update the title of a conversation."""
    conn = _get_connection()
    try:
        now = datetime.now().isoformat()
        conn.execute(
            "UPDATE conversations SET title = ?, updated_at = ? WHERE id = ?",
            (title, now, conversation_id)
        )
        conn.commit()
    finally:
        conn.close()


def save_message(conversation_id, role, content):
    """Save a message to a conversation."""
    conn = _get_connection()
    try:
        now = datetime.now().isoformat()
        conn.execute(
            "INSERT INTO messages (conversation_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
            (conversation_id, role, content, now)
        )
        conn.execute(
            "UPDATE conversations SET updated_at = ? WHERE id = ?",
            (now, conversation_id)
        )
        conn.commit()
    finally:
        conn.close()


def load_messages(conversation_id):
    """Load all messages for a conversation, ordered by timestamp."""
    conn = _get_connection()
    try:
        rows = conn.execute(
            "SELECT role, content FROM messages WHERE conversation_id = ? ORDER BY timestamp ASC",
            (conversation_id,)
        ).fetchall()
        return [{"role": row["role"], "content": row["content"]} for row in rows]
    finally:
        conn.close()


def list_conversations():
    """List all conversations, most recent first."""
    conn = _get_connection()
    try:
        rows = conn.execute(
            "SELECT id, title, created_at, updated_at FROM conversations ORDER BY updated_at DESC"
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def delete_conversation(conversation_id):
    """Delete a conversation and all its messages (cascade)."""
    conn = _get_connection()
    try:
        conn.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))
        conn.commit()
        logger.info(f"Conversation deleted: {conversation_id}")
    finally:
        conn.close()


def link_file_to_conversation(conversation_id, file_name, collection_name):
    """Associate an uploaded file with a conversation."""
    conn = _get_connection()
    try:
        conn.execute(
            "INSERT INTO conversation_files (conversation_id, file_name, collection_name) VALUES (?, ?, ?)",
            (conversation_id, file_name, collection_name)
        )
        conn.commit()
        logger.info(f"File '{file_name}' linked to conversation {conversation_id}")
    finally:
        conn.close()


def get_conversation_files(conversation_id):
    """Get all files associated with a conversation."""
    conn = _get_connection()
    try:
        rows = conn.execute(
            "SELECT file_name, collection_name FROM conversation_files WHERE conversation_id = ?",
            (conversation_id,)
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()
