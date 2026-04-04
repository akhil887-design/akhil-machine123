import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.engine import Connection
from sqlalchemy.exc import IntegrityError

DB_PATH = Path("placement_app.db")

TEST_BLUEPRINTS: Dict[str, Dict[str, object]] = {
    "Aptitude": {
        "description": "Quantitative, logical, and verbal reasoning practice.",
        "duration_minutes": 20,
        "max_questions": 10,
    },
    "Technical": {
        "description": "Programming and computer-science fundamentals.",
        "duration_minutes": 20,
        "max_questions": 10,
    },
    "Psychometric": {
        "description": "Personality and workplace behavior assessment.",
        "duration_minutes": 15,
        "max_questions": 10,
    },
}

QUESTION_BANK: Dict[str, List[Dict[str, object]]] = {
    "Aptitude": [
        {
            "question_text": "If a train covers 180 km in 3 hours, what is its average speed?",
            "options": ["50 km/h", "55 km/h", "60 km/h", "65 km/h"],
            "correct_option": 2,
            "difficulty": "Easy",
            "topic": "Speed",
        },
        {
            "question_text": "What is 25% of 480?",
            "options": ["100", "110", "120", "130"],
            "correct_option": 2,
            "difficulty": "Easy",
            "topic": "Percentages",
        },
        {
            "question_text": "Choose the next number in the series: 3, 6, 12, 24, ?",
            "options": ["36", "42", "48", "54"],
            "correct_option": 2,
            "difficulty": "Easy",
            "topic": "Series",
        },
        {
            "question_text": "A sum becomes 2 times in 5 years at simple interest. In how many years will it become 3 times?",
            "options": ["8 years", "10 years", "12 years", "15 years"],
            "correct_option": 1,
            "difficulty": "Medium",
            "topic": "Simple Interest",
        },
        {
            "question_text": "Find the odd one out: 2, 3, 5, 9, 11",
            "options": ["2", "3", "9", "11"],
            "correct_option": 2,
            "difficulty": "Easy",
            "topic": "Logic",
        },
        {
            "question_text": "If the ratio of boys to girls is 7:5 and total students are 60, how many girls are there?",
            "options": ["20", "24", "25", "28"],
            "correct_option": 2,
            "difficulty": "Medium",
            "topic": "Ratio",
        },
        {
            "question_text": "Choose the synonym of 'Meticulous'.",
            "options": ["Careless", "Detailed", "Quick", "Rude"],
            "correct_option": 1,
            "difficulty": "Easy",
            "topic": "Verbal",
        },
        {
            "question_text": "A can do a work in 12 days, B in 18 days. How many days if they work together?",
            "options": ["6.8 days", "7.2 days", "7.5 days", "8.0 days"],
            "correct_option": 1,
            "difficulty": "Medium",
            "topic": "Time and Work",
        },
        {
            "question_text": "If all roses are flowers and some flowers are red, which conclusion is definitely true?",
            "options": [
                "All roses are red",
                "Some roses may be red",
                "No roses are red",
                "All red things are roses",
            ],
            "correct_option": 1,
            "difficulty": "Medium",
            "topic": "Syllogism",
        },
        {
            "question_text": "What is the compound interest on 1000 at 10% for 2 years?",
            "options": ["200", "210", "220", "230"],
            "correct_option": 1,
            "difficulty": "Medium",
            "topic": "Compound Interest",
        },
        {
            "question_text": "Find missing term: AZ, BY, CX, ?",
            "options": ["DW", "DX", "EV", "FV"],
            "correct_option": 0,
            "difficulty": "Medium",
            "topic": "Pattern",
        },
        {
            "question_text": "If 4x + 3 = 27, x = ?",
            "options": ["5", "6", "7", "8"],
            "correct_option": 1,
            "difficulty": "Easy",
            "topic": "Algebra",
        },
    ],
    "Technical": [
        {
            "question_text": "What is the output type of len([1, 2, 3]) in Python?",
            "options": ["str", "int", "list", "float"],
            "correct_option": 1,
            "difficulty": "Easy",
            "topic": "Python",
        },
        {
            "question_text": "Which data structure uses FIFO ordering?",
            "options": ["Stack", "Queue", "Tree", "Graph"],
            "correct_option": 1,
            "difficulty": "Easy",
            "topic": "DSA",
        },
        {
            "question_text": "Which SQL clause is used to filter grouped data?",
            "options": ["WHERE", "GROUP BY", "HAVING", "ORDER BY"],
            "correct_option": 2,
            "difficulty": "Medium",
            "topic": "SQL",
        },
        {
            "question_text": "What is the time complexity of binary search in a sorted array?",
            "options": ["O(n)", "O(log n)", "O(n log n)", "O(1)"],
            "correct_option": 1,
            "difficulty": "Easy",
            "topic": "Algorithms",
        },
        {
            "question_text": "In OOP, which principle allows using a common interface for different types?",
            "options": ["Encapsulation", "Inheritance", "Polymorphism", "Abstraction"],
            "correct_option": 2,
            "difficulty": "Medium",
            "topic": "OOP",
        },
        {
            "question_text": "Which HTTP method is idempotent?",
            "options": ["POST", "PATCH", "GET", "CONNECT"],
            "correct_option": 2,
            "difficulty": "Medium",
            "topic": "Web",
        },
        {
            "question_text": "Git command to create a new branch and switch to it:",
            "options": ["git branch -n", "git switch -c", "git checkout", "git init -b"],
            "correct_option": 1,
            "difficulty": "Easy",
            "topic": "Git",
        },
        {
            "question_text": "Which normalization form removes transitive dependencies?",
            "options": ["1NF", "2NF", "3NF", "BCNF"],
            "correct_option": 2,
            "difficulty": "Hard",
            "topic": "DBMS",
        },
        {
            "question_text": "What does REST stand for?",
            "options": [
                "Remote Execution Standard Transfer",
                "Representational State Transfer",
                "Reliable Service Transport",
                "Resource Session Tracking",
            ],
            "correct_option": 1,
            "difficulty": "Easy",
            "topic": "Web",
        },
        {
            "question_text": "Which statement about Python tuples is correct?",
            "options": [
                "Tuples are mutable",
                "Tuples are unordered like sets",
                "Tuples are immutable",
                "Tuples cannot hold mixed data types",
            ],
            "correct_option": 2,
            "difficulty": "Easy",
            "topic": "Python",
        },
        {
            "question_text": "Which index improves search speed but may slow inserts?",
            "options": ["Primary key only", "Database view", "B-tree index", "Trigger"],
            "correct_option": 2,
            "difficulty": "Medium",
            "topic": "DBMS",
        },
        {
            "question_text": "In networking, what does DNS primarily do?",
            "options": [
                "Encrypt data packets",
                "Map domain names to IP addresses",
                "Route packets between routers",
                "Allocate MAC addresses",
            ],
            "correct_option": 1,
            "difficulty": "Easy",
            "topic": "Networks",
        },
    ],
    "Psychometric": [
        {
            "question_text": "When deadlines are tight, I stay calm and organize tasks before acting.",
            "options": [
                "Strongly Disagree",
                "Disagree",
                "Neutral",
                "Agree",
                "Strongly Agree",
            ],
            "correct_option": 3,
            "difficulty": "N/A",
            "topic": "Emotional Stability",
        },
        {
            "question_text": "I enjoy collaborating with people from different backgrounds.",
            "options": [
                "Strongly Disagree",
                "Disagree",
                "Neutral",
                "Agree",
                "Strongly Agree",
            ],
            "correct_option": 4,
            "difficulty": "N/A",
            "topic": "Teamwork",
        },
        {
            "question_text": "I prefer planning my week with clear milestones and priorities.",
            "options": [
                "Strongly Disagree",
                "Disagree",
                "Neutral",
                "Agree",
                "Strongly Agree",
            ],
            "correct_option": 4,
            "difficulty": "N/A",
            "topic": "Conscientiousness",
        },
        {
            "question_text": "I am comfortable making decisions with limited information.",
            "options": [
                "Strongly Disagree",
                "Disagree",
                "Neutral",
                "Agree",
                "Strongly Agree",
            ],
            "correct_option": 3,
            "difficulty": "N/A",
            "topic": "Decision Making",
        },
        {
            "question_text": "I actively seek feedback and use it to improve my work.",
            "options": [
                "Strongly Disagree",
                "Disagree",
                "Neutral",
                "Agree",
                "Strongly Agree",
            ],
            "correct_option": 4,
            "difficulty": "N/A",
            "topic": "Growth Mindset",
        },
        {
            "question_text": "I usually finish assignments well before the deadline.",
            "options": [
                "Strongly Disagree",
                "Disagree",
                "Neutral",
                "Agree",
                "Strongly Agree",
            ],
            "correct_option": 3,
            "difficulty": "N/A",
            "topic": "Reliability",
        },
        {
            "question_text": "In conflicts, I first try to understand the other person's perspective.",
            "options": [
                "Strongly Disagree",
                "Disagree",
                "Neutral",
                "Agree",
                "Strongly Agree",
            ],
            "correct_option": 4,
            "difficulty": "N/A",
            "topic": "Conflict Management",
        },
        {
            "question_text": "I adapt quickly when team priorities change unexpectedly.",
            "options": [
                "Strongly Disagree",
                "Disagree",
                "Neutral",
                "Agree",
                "Strongly Agree",
            ],
            "correct_option": 3,
            "difficulty": "N/A",
            "topic": "Adaptability",
        },
        {
            "question_text": "I can communicate complex ideas in a simple way.",
            "options": [
                "Strongly Disagree",
                "Disagree",
                "Neutral",
                "Agree",
                "Strongly Agree",
            ],
            "correct_option": 3,
            "difficulty": "N/A",
            "topic": "Communication",
        },
        {
            "question_text": "I stay motivated even when initial attempts fail.",
            "options": [
                "Strongly Disagree",
                "Disagree",
                "Neutral",
                "Agree",
                "Strongly Agree",
            ],
            "correct_option": 4,
            "difficulty": "N/A",
            "topic": "Resilience",
        },
        {
            "question_text": "I often volunteer for leadership responsibilities in group tasks.",
            "options": [
                "Strongly Disagree",
                "Disagree",
                "Neutral",
                "Agree",
                "Strongly Agree",
            ],
            "correct_option": 3,
            "difficulty": "N/A",
            "topic": "Leadership",
        },
        {
            "question_text": "I reflect on what went well and what can improve after every major task.",
            "options": [
                "Strongly Disagree",
                "Disagree",
                "Neutral",
                "Agree",
                "Strongly Agree",
            ],
            "correct_option": 4,
            "difficulty": "N/A",
            "topic": "Self Awareness",
        },
    ],
}


def get_database_url() -> str:
    database_url = os.getenv("DATABASE_URL", "").strip()
    if not database_url:
        return f"sqlite:///{DB_PATH}"

    # Normalize common Postgres URL formats for SQLAlchemy + psycopg.
    if database_url.startswith("postgres://"):
        return database_url.replace("postgres://", "postgresql+psycopg://", 1)
    if database_url.startswith("postgresql://"):
        return database_url.replace("postgresql://", "postgresql+psycopg://", 1)
    return database_url


@st.cache_resource(show_spinner=False)
def get_engine() -> Engine:
    url = get_database_url()
    connect_args: Dict[str, Any] = {}
    if url.startswith("sqlite"):
        connect_args = {"check_same_thread": False}
    return create_engine(url, future=True, pool_pre_ping=True, connect_args=connect_args)


def fetch_all(conn: Connection, query: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    rows = conn.execute(text(query), params or {}).mappings().all()
    return [dict(row) for row in rows]


def fetch_one(conn: Connection, query: str, params: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
    row = conn.execute(text(query), params or {}).mappings().first()
    return dict(row) if row else None


def initialize_database() -> None:
    engine = get_engine()
    is_sqlite = engine.dialect.name == "sqlite"

    students_ddl = """
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        full_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        github_url TEXT,
        campus TEXT,
        department TEXT,
        passcode TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """ if is_sqlite else """
    CREATE TABLE IF NOT EXISTS students (
        id BIGSERIAL PRIMARY KEY,
        full_name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        github_url TEXT,
        campus TEXT,
        department TEXT,
        passcode TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """

    tests_ddl = """
    CREATE TABLE IF NOT EXISTS tests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        test_name TEXT NOT NULL UNIQUE,
        description TEXT NOT NULL,
        duration_minutes INTEGER NOT NULL,
        max_questions INTEGER NOT NULL
    )
    """ if is_sqlite else """
    CREATE TABLE IF NOT EXISTS tests (
        id BIGSERIAL PRIMARY KEY,
        test_name TEXT NOT NULL UNIQUE,
        description TEXT NOT NULL,
        duration_minutes INTEGER NOT NULL,
        max_questions INTEGER NOT NULL
    )
    """

    questions_ddl = """
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        test_id INTEGER NOT NULL,
        question_text TEXT NOT NULL,
        options_json TEXT NOT NULL,
        correct_option INTEGER NOT NULL,
        difficulty TEXT NOT NULL,
        topic TEXT NOT NULL,
        FOREIGN KEY(test_id) REFERENCES tests(id)
    )
    """ if is_sqlite else """
    CREATE TABLE IF NOT EXISTS questions (
        id BIGSERIAL PRIMARY KEY,
        test_id BIGINT NOT NULL,
        question_text TEXT NOT NULL,
        options_json TEXT NOT NULL,
        correct_option INTEGER NOT NULL,
        difficulty TEXT NOT NULL,
        topic TEXT NOT NULL,
        FOREIGN KEY(test_id) REFERENCES tests(id)
    )
    """

    attempts_ddl = """
    CREATE TABLE IF NOT EXISTS attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER NOT NULL,
        test_id INTEGER NOT NULL,
        score REAL NOT NULL,
        percentile REAL NOT NULL,
        correct_answers INTEGER NOT NULL,
        total_questions INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY(student_id) REFERENCES students(id),
        FOREIGN KEY(test_id) REFERENCES tests(id)
    )
    """ if is_sqlite else """
    CREATE TABLE IF NOT EXISTS attempts (
        id BIGSERIAL PRIMARY KEY,
        student_id BIGINT NOT NULL,
        test_id BIGINT NOT NULL,
        score DOUBLE PRECISION NOT NULL,
        percentile DOUBLE PRECISION NOT NULL,
        correct_answers INTEGER NOT NULL,
        total_questions INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY(student_id) REFERENCES students(id),
        FOREIGN KEY(test_id) REFERENCES tests(id)
    )
    """

    attempt_answers_ddl = """
    CREATE TABLE IF NOT EXISTS attempt_answers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        attempt_id INTEGER NOT NULL,
        question_id INTEGER NOT NULL,
        selected_option INTEGER NOT NULL,
        is_correct INTEGER NOT NULL,
        FOREIGN KEY(attempt_id) REFERENCES attempts(id),
        FOREIGN KEY(question_id) REFERENCES questions(id)
    )
    """ if is_sqlite else """
    CREATE TABLE IF NOT EXISTS attempt_answers (
        id BIGSERIAL PRIMARY KEY,
        attempt_id BIGINT NOT NULL,
        question_id BIGINT NOT NULL,
        selected_option INTEGER NOT NULL,
        is_correct INTEGER NOT NULL,
        FOREIGN KEY(attempt_id) REFERENCES attempts(id),
        FOREIGN KEY(question_id) REFERENCES questions(id)
    )
    """

    with engine.begin() as conn:
        if is_sqlite:
            conn.execute(text("PRAGMA foreign_keys = ON"))
        conn.execute(text(students_ddl))
        conn.execute(text(tests_ddl))
        conn.execute(text(questions_ddl))
        conn.execute(text(attempts_ddl))
        conn.execute(text(attempt_answers_ddl))

    seed_tests(engine)
    seed_questions(engine)


def seed_tests(engine: Engine) -> None:
    with engine.begin() as conn:
        for test_name, data in TEST_BLUEPRINTS.items():
            conn.execute(
                text(
                    """
                    INSERT INTO tests (test_name, description, duration_minutes, max_questions)
                    VALUES (:test_name, :description, :duration_minutes, :max_questions)
                    ON CONFLICT (test_name) DO NOTHING
                    """
                ),
                {
                    "test_name": test_name,
                    "description": str(data["description"]),
                    "duration_minutes": int(data["duration_minutes"]),
                    "max_questions": int(data["max_questions"]),
                },
            )


def seed_questions(engine: Engine) -> None:
    with engine.begin() as conn:
        test_rows = fetch_all(conn, "SELECT id, test_name FROM tests")
        test_id_by_name = {row["test_name"]: int(row["id"]) for row in test_rows}

        count_rows = fetch_all(
            conn, "SELECT test_id, COUNT(*) AS count FROM questions GROUP BY test_id"
        )
        existing_counts = {int(row["test_id"]): int(row["count"]) for row in count_rows}

        for test_name, questions in QUESTION_BANK.items():
            test_id = test_id_by_name[test_name]
            if existing_counts.get(test_id, 0) > 0:
                continue

            for q in questions:
                conn.execute(
                    text(
                        """
                        INSERT INTO questions (
                            test_id, question_text, options_json, correct_option, difficulty, topic
                        ) VALUES (
                            :test_id, :question_text, :options_json, :correct_option, :difficulty, :topic
                        )
                        """
                    ),
                    {
                        "test_id": test_id,
                        "question_text": str(q["question_text"]),
                        "options_json": json.dumps(q["options"]),
                        "correct_option": int(q["correct_option"]),
                        "difficulty": str(q["difficulty"]),
                        "topic": str(q["topic"]),
                    },
                )


def get_tests() -> pd.DataFrame:
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql_query(
            text(
                """
                SELECT t.id, t.test_name, t.description, t.duration_minutes, t.max_questions,
                       COUNT(q.id) AS question_bank_size
                FROM tests t
                LEFT JOIN questions q ON q.test_id = t.id
                GROUP BY t.id, t.test_name, t.description, t.duration_minutes, t.max_questions
                ORDER BY t.test_name
                """
            ),
            conn,
        )
    return df


def create_student(
    full_name: str,
    email: str,
    passcode: str,
    github_url: str,
    campus: str,
    department: str,
) -> Tuple[bool, str]:
    engine = get_engine()
    try:
        with engine.begin() as conn:
            conn.execute(
                text(
                    """
                    INSERT INTO students (full_name, email, github_url, campus, department, passcode, created_at)
                    VALUES (:full_name, :email, :github_url, :campus, :department, :passcode, :created_at)
                    """
                ),
                {
                    "full_name": full_name.strip(),
                    "email": email.strip().lower(),
                    "github_url": github_url.strip(),
                    "campus": campus.strip(),
                    "department": department.strip(),
                    "passcode": passcode.strip(),
                    "created_at": datetime.utcnow().isoformat(),
                },
            )
    except IntegrityError:
        return False, "This email is already registered. Please log in."
    return True, "Registration completed."


def authenticate_student(email: str, passcode: str) -> Optional[Dict[str, object]]:
    engine = get_engine()
    with engine.connect() as conn:
        row = fetch_one(
            conn,
            """
            SELECT id, full_name, email, github_url, campus, department
            FROM students
            WHERE email = :email AND passcode = :passcode
            """,
            {"email": email.strip().lower(), "passcode": passcode.strip()},
        )
    return row if row else None


def get_questions_for_test(test_id: int, limit: int) -> List[Dict[str, object]]:
    engine = get_engine()
    with engine.connect() as conn:
        rows = fetch_all(
            conn,
            """
            SELECT id, question_text, options_json, correct_option, difficulty, topic
            FROM questions
            WHERE test_id = :test_id
            ORDER BY RANDOM()
            LIMIT :limit
            """,
            {"test_id": test_id, "limit": limit},
        )

    prepared = []
    for row in rows:
        prepared.append(
            {
                "id": row["id"],
                "question_text": row["question_text"],
                "options": json.loads(str(row["options_json"])),
                "correct_option": row["correct_option"],
                "difficulty": row["difficulty"],
                "topic": row["topic"],
            }
        )
    return prepared


def calculate_percentile(conn: Connection, test_id: int, score: float) -> float:
    rows = fetch_all(conn, "SELECT score FROM attempts WHERE test_id = :test_id", {"test_id": test_id})
    if not rows:
        return 100.0
    below_or_equal = sum(1 for row in rows if float(row["score"]) <= score)
    return round((below_or_equal / len(rows)) * 100, 2)


def store_attempt(
    student_id: int,
    test_id: int,
    answers: Dict[int, int],
    questions: List[Dict[str, object]],
) -> Dict[str, float]:
    correct = 0
    total = len(questions)
    details = []
    topic_hits: Dict[str, int] = {}
    topic_totals: Dict[str, int] = {}

    for q in questions:
        question_id = int(q["id"])
        selected_option = int(answers.get(question_id, -1))
        is_correct = selected_option == int(q["correct_option"])
        if is_correct:
            correct += 1
        details.append((question_id, selected_option, 1 if is_correct else 0))

        topic = str(q["topic"])
        topic_totals[topic] = topic_totals.get(topic, 0) + 1
        if is_correct:
            topic_hits[topic] = topic_hits.get(topic, 0) + 1

    score = round((correct / total) * 100, 2) if total else 0.0
    engine = get_engine()
    with engine.begin() as conn:
        percentile = calculate_percentile(conn, test_id, score)
        created_at = datetime.utcnow().isoformat()

        if conn.engine.dialect.name == "postgresql":
            attempt_id = int(
                conn.execute(
                    text(
                        """
                        INSERT INTO attempts (
                            student_id, test_id, score, percentile, correct_answers, total_questions, created_at
                        )
                        VALUES (:student_id, :test_id, :score, :percentile, :correct_answers, :total_questions, :created_at)
                        RETURNING id
                        """
                    ),
                    {
                        "student_id": student_id,
                        "test_id": test_id,
                        "score": score,
                        "percentile": percentile,
                        "correct_answers": correct,
                        "total_questions": total,
                        "created_at": created_at,
                    },
                ).scalar_one()
            )
        else:
            result = conn.execute(
                text(
                    """
                    INSERT INTO attempts (
                        student_id, test_id, score, percentile, correct_answers, total_questions, created_at
                    )
                    VALUES (:student_id, :test_id, :score, :percentile, :correct_answers, :total_questions, :created_at)
                    """
                ),
                {
                    "student_id": student_id,
                    "test_id": test_id,
                    "score": score,
                    "percentile": percentile,
                    "correct_answers": correct,
                    "total_questions": total,
                    "created_at": created_at,
                },
            )
            attempt_id = int(result.lastrowid or 0)

        conn.execute(
            text(
                """
                INSERT INTO attempt_answers (attempt_id, question_id, selected_option, is_correct)
                VALUES (:attempt_id, :question_id, :selected_option, :is_correct)
                """
            ),
            [
                {
                    "attempt_id": attempt_id,
                    "question_id": qid,
                    "selected_option": opt,
                    "is_correct": result,
                }
                for qid, opt, result in details
            ],
        )

    per_topic_scores = {
        topic: round((topic_hits.get(topic, 0) / total_q) * 100, 2)
        for topic, total_q in topic_totals.items()
    }

    return {
        "score": score,
        "percentile": percentile,
        "correct": float(correct),
        "total": float(total),
        "attempt_id": float(attempt_id),
        "per_topic_scores": per_topic_scores,
    }


def get_student_attempts(student_id: int) -> pd.DataFrame:
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql_query(
            text(
                """
                SELECT a.id, t.test_name, a.score, a.percentile, a.correct_answers, a.total_questions, a.created_at
                FROM attempts a
                JOIN tests t ON t.id = a.test_id
                WHERE a.student_id = :student_id
                ORDER BY a.created_at DESC
                """
            ),
            conn,
            params={"student_id": student_id},
        )
    return df


def get_leaderboard(limit: int = 50) -> pd.DataFrame:
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql_query(
            text(
                """
                WITH student_scores AS (
                    SELECT s.id AS student_id,
                           s.full_name,
                           s.github_url,
                           COUNT(a.id) AS attempts_count,
                           AVG(a.score) AS avg_score,
                           MAX(a.score) AS best_score
                    FROM students s
                    LEFT JOIN attempts a ON a.student_id = s.id
                    GROUP BY s.id, s.full_name, s.github_url
                )
                SELECT student_id, full_name, github_url, attempts_count,
                       ROUND(COALESCE(avg_score, 0), 2) AS avg_score,
                       ROUND(COALESCE(best_score, 0), 2) AS best_score
                FROM student_scores
                ORDER BY avg_score DESC, best_score DESC, attempts_count DESC, full_name ASC
                LIMIT :limit
                """
            ),
            conn,
            params={"limit": limit},
        )
    if not df.empty:
        df.insert(0, "rank", range(1, len(df) + 1))
    return df


def get_testwise_rankings(student_id: int) -> pd.DataFrame:
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql_query(
            text(
                """
                WITH latest AS (
                    SELECT a.student_id, a.test_id, MAX(a.created_at) AS latest_attempt
                    FROM attempts a
                    GROUP BY a.student_id, a.test_id
                ),
                scored AS (
                    SELECT t.test_name, s.full_name, a.student_id, a.score,
                           ROW_NUMBER() OVER (
                               PARTITION BY a.test_id
                               ORDER BY a.score DESC, a.created_at ASC
                           ) AS test_rank
                    FROM latest l
                    JOIN attempts a ON a.student_id = l.student_id
                                   AND a.test_id = l.test_id
                                   AND a.created_at = l.latest_attempt
                    JOIN students s ON s.id = a.student_id
                    JOIN tests t ON t.id = a.test_id
                )
                SELECT test_name, full_name, score, test_rank
                FROM scored
                WHERE student_id = :student_id
                ORDER BY test_name
                """
            ),
            conn,
            params={"student_id": student_id},
        )
    return df


def apply_mac_style() -> None:
    st.markdown(
        """
        <style>
            :root {
                --mac-bg: #f4f5f7;
                --mac-card: rgba(255, 255, 255, 0.72);
                --mac-border: rgba(255, 255, 255, 0.55);
                --mac-shadow: 0 14px 34px rgba(15, 23, 42, 0.14);
                --text-main: #111827;
                --text-muted: #6b7280;
                --accent-blue: #0a84ff;
                --accent-green: #30d158;
                --accent-purple: #bf5af2;
                --accent-orange: #ff9f0a;
            }

            .stApp {
                background: radial-gradient(circle at top left, #ffffff 0%, var(--mac-bg) 40%);
                color: var(--text-main);
            }

            .hero {
                background: linear-gradient(125deg, rgba(10,132,255,0.95), rgba(191,90,242,0.95));
                color: #ffffff;
                border-radius: 18px;
                padding: 1.4rem 1.6rem;
                margin-bottom: 1.2rem;
                box-shadow: var(--mac-shadow);
            }

            .hero h1 {
                margin: 0;
                font-size: 1.9rem;
            }

            .hero p {
                margin: 0.3rem 0 0;
                font-size: 0.95rem;
                opacity: 0.95;
            }

            .glass-card {
                background: var(--mac-card);
                backdrop-filter: blur(16px);
                border: 1px solid var(--mac-border);
                box-shadow: var(--mac-shadow);
                border-radius: 18px;
                padding: 1.1rem 1.2rem;
                margin-bottom: 0.9rem;
            }

            .metric-chip {
                border-radius: 12px;
                padding: 0.6rem 0.75rem;
                margin-bottom: 0.55rem;
                color: white;
                font-weight: 600;
            }

            .chip-blue { background: linear-gradient(120deg, #0a84ff, #64d2ff); }
            .chip-green { background: linear-gradient(120deg, #30d158, #7dff8e); color: #083d15; }
            .chip-purple { background: linear-gradient(120deg, #bf5af2, #da8cff); }
            .chip-orange { background: linear-gradient(120deg, #ff9f0a, #ffd60a); color: #5b3a00; }

            .subtle {
                color: var(--text-muted);
                font-size: 0.92rem;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def initialize_session_state() -> None:
    defaults = {
        "user": None,
        "active_test": None,
        "active_questions": [],
        "answers": {},
        "last_result": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def sidebar_auth() -> None:
    st.sidebar.markdown("## Student Access")
    if st.session_state["user"]:
        user = st.session_state["user"]
        st.sidebar.success(f"Logged in as {user['full_name']}")
        st.sidebar.caption(user["email"])
        if user.get("github_url"):
            st.sidebar.markdown(f"[GitHub / Portfolio]({user['github_url']})")
        if st.sidebar.button("Logout", type="secondary", use_container_width=True):
            st.session_state["user"] = None
            st.session_state["active_test"] = None
            st.session_state["active_questions"] = []
            st.session_state["answers"] = {}
            st.session_state["last_result"] = None
            st.rerun()
        return

    auth_mode = st.sidebar.radio("Mode", ["Login", "Register"], horizontal=True)

    if auth_mode == "Register":
        with st.sidebar.form("register_form"):
            full_name = st.text_input("Full Name")
            email = st.text_input("Email")
            passcode = st.text_input("Passcode", type="password")
            github_url = st.text_input("GitHub / LinkedIn / Portfolio URL")
            campus = st.text_input("Campus")
            department = st.text_input("Department")
            submitted = st.form_submit_button("Create Account", use_container_width=True)
            if submitted:
                if not full_name or not email or not passcode:
                    st.sidebar.error("Full name, email, and passcode are required.")
                else:
                    ok, message = create_student(
                        full_name, email, passcode, github_url, campus, department
                    )
                    if ok:
                        st.sidebar.success(message)
                    else:
                        st.sidebar.error(message)
    else:
        with st.sidebar.form("login_form"):
            email = st.text_input("Email")
            passcode = st.text_input("Passcode", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)
            if submitted:
                user = authenticate_student(email, passcode)
                if user:
                    st.session_state["user"] = user
                    st.sidebar.success("Login successful.")
                    st.rerun()
                else:
                    st.sidebar.error("Invalid email or passcode.")


def hero_section() -> None:
    st.markdown(
        """
        <div class="hero">
            <h1>Placement Assessment Studio</h1>
            <p>
                Practice question bank + psychometric evaluations + real-time leaderboard rankings.
                Fully database-driven and runs without AI dependency.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_catalog() -> None:
    tests_df = get_tests()
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("Assessment Catalog")
    st.caption("All questions and answer keys are stored in the database.")
    st.dataframe(
        tests_df.rename(
            columns={
                "test_name": "Test",
                "description": "Description",
                "duration_minutes": "Duration (mins)",
                "max_questions": "Questions / Attempt",
                "question_bank_size": "Bank Size",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)


def start_test_area() -> None:
    user = st.session_state["user"]
    if not user:
        st.info("Login from the sidebar to begin tests and save your performance.")
        return

    tests_df = get_tests()
    test_lookup = {
        row["test_name"]: {
            "id": int(row["id"]),
            "duration": int(row["duration_minutes"]),
            "max_questions": int(row["max_questions"]),
            "description": row["description"],
        }
        for _, row in tests_df.iterrows()
    }

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("Take a Test")
    selected_test = st.selectbox(
        "Choose assessment type", list(test_lookup.keys()), key="test_selector"
    )
    config = test_lookup[selected_test]
    st.caption(
        f"{config['description']} • {config['duration']} minutes • {config['max_questions']} questions"
    )

    if st.button("Start / Reset Attempt", type="primary", use_container_width=True):
        st.session_state["active_test"] = {
            "id": config["id"],
            "name": selected_test,
            "duration": config["duration"],
            "max_questions": config["max_questions"],
        }
        st.session_state["active_questions"] = get_questions_for_test(
            config["id"], config["max_questions"]
        )
        st.session_state["answers"] = {}
        st.session_state["last_result"] = None
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def test_runner() -> None:
    active_test = st.session_state["active_test"]
    user = st.session_state["user"]
    questions = st.session_state["active_questions"]

    if not active_test or not questions or not user:
        return

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader(f"Live Attempt: {active_test['name']}")
    st.caption(
        f"{active_test['max_questions']} questions | Recommended {active_test['duration']} mins"
    )

    with st.form("test_form"):
        for idx, q in enumerate(questions, start=1):
            st.markdown(
                f"**Q{idx}. {q['question_text']}**  \n"
                f"<span class='subtle'>Topic: {q['topic']} • Difficulty: {q['difficulty']}</span>",
                unsafe_allow_html=True,
            )
            selected = st.radio(
                f"Select answer for question {idx}",
                options=list(range(len(q["options"]))),
                format_func=lambda x, opts=q["options"]: opts[x],
                index=None,
                key=f"q_{q['id']}",
            )
            if selected is not None:
                st.session_state["answers"][q["id"]] = selected

        submitted = st.form_submit_button("Submit Attempt", use_container_width=True)
        if submitted:
            if len(st.session_state["answers"]) < len(questions):
                st.error("Answer all questions before submitting.")
            else:
                result = store_attempt(
                    student_id=int(user["id"]),
                    test_id=int(active_test["id"]),
                    answers=st.session_state["answers"],
                    questions=questions,
                )
                st.session_state["last_result"] = result
                st.success("Attempt submitted and saved to database.")
                st.session_state["active_test"] = None
                st.session_state["active_questions"] = []
                st.session_state["answers"] = {}
                st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


def result_panel() -> None:
    result = st.session_state["last_result"]
    if not result:
        return

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("Latest Attempt Result")
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(
        f"<div class='metric-chip chip-blue'>Score: {result['score']}%</div>",
        unsafe_allow_html=True,
    )
    c2.markdown(
        f"<div class='metric-chip chip-green'>Percentile: {result['percentile']}%</div>",
        unsafe_allow_html=True,
    )
    c3.markdown(
        f"<div class='metric-chip chip-purple'>Correct: {int(result['correct'])}/{int(result['total'])}</div>",
        unsafe_allow_html=True,
    )
    c4.markdown(
        f"<div class='metric-chip chip-orange'>Attempt ID: {int(result['attempt_id'])}</div>",
        unsafe_allow_html=True,
    )

    topic_scores = result["per_topic_scores"]
    if topic_scores:
        topic_df = pd.DataFrame(
            {"Topic": list(topic_scores.keys()), "Score (%)": list(topic_scores.values())}
        ).sort_values("Score (%)", ascending=False)
        fig = px.bar(
            topic_df,
            x="Topic",
            y="Score (%)",
            title="Topic-wise Performance (Latest Attempt)",
            color="Score (%)",
            color_continuous_scale="Blues",
        )
        fig.update_layout(height=320, margin=dict(l=20, r=20, t=50, b=20))
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)


def dashboard(user: Optional[Dict[str, object]]) -> None:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("Performance Dashboard")

    if not user:
        st.info("Login to unlock your personalized performance dashboard.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    attempts = get_student_attempts(int(user["id"]))
    if attempts.empty:
        st.info("No attempts yet. Start any test to generate analytics.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    avg_score = round(float(attempts["score"].mean()), 2)
    best_score = round(float(attempts["score"].max()), 2)
    avg_percentile = round(float(attempts["percentile"].mean()), 2)
    total_attempts = int(len(attempts))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Average Score", f"{avg_score}%")
    m2.metric("Best Score", f"{best_score}%")
    m3.metric("Average Percentile", f"{avg_percentile}%")
    m4.metric("Attempts", total_attempts)

    attempts["created_at"] = pd.to_datetime(attempts["created_at"])
    attempts = attempts.sort_values("created_at")
    trend = px.line(
        attempts,
        x="created_at",
        y="score",
        color="test_name",
        markers=True,
        title="Score Trend Across Attempts",
    )
    trend.update_layout(height=330, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(trend, use_container_width=True)

    test_summary = (
        attempts.groupby("test_name", as_index=False)
        .agg(
            average_score=("score", "mean"),
            best_score=("score", "max"),
            attempts=("id", "count"),
        )
        .round(2)
    )
    st.dataframe(test_summary, use_container_width=True, hide_index=True)

    rank_df = get_testwise_rankings(int(user["id"]))
    if not rank_df.empty:
        st.markdown("#### Your Test-wise Current Rank")
        st.dataframe(rank_df, use_container_width=True, hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)


def leaderboard_panel(current_user: Optional[Dict[str, object]]) -> None:
    board = get_leaderboard(limit=50)
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.subheader("Global Leaderboard")
    st.caption("Ranking is based on average score, then best score and attempt volume.")

    if board.empty:
        st.info("No results available yet.")
        st.markdown("</div>", unsafe_allow_html=True)
        return

    board_display = board.copy()
    board_display["profile"] = board_display["github_url"].apply(
        lambda x: x if x and str(x).strip() else "N/A"
    )
    board_display = board_display[
        ["rank", "full_name", "avg_score", "best_score", "attempts_count", "profile"]
    ].rename(
        columns={
            "full_name": "Student",
            "avg_score": "Average Score",
            "best_score": "Best Score",
            "attempts_count": "Attempts",
            "profile": "GitHub/Portfolio",
        }
    )
    st.dataframe(board_display, use_container_width=True, hide_index=True)

    if current_user:
        my_row = board[board["student_id"] == int(current_user["id"])]
        if not my_row.empty:
            my_rank = int(my_row.iloc[0]["rank"])
            st.success(f"Your current global rank: #{my_rank}")
        else:
            st.info("Complete your first attempt to appear on leaderboard.")
    st.markdown("</div>", unsafe_allow_html=True)


def main() -> None:
    st.set_page_config(
        page_title="Placement Assessment Studio",
        page_icon="🎯",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_database()
    initialize_session_state()
    apply_mac_style()
    sidebar_auth()
    hero_section()

    col_left, col_right = st.columns([1.05, 1.25], gap="large")
    with col_left:
        show_catalog()
        start_test_area()
        result_panel()

    with col_right:
        dashboard(st.session_state["user"])
        leaderboard_panel(st.session_state["user"])

    test_runner()

    st.caption(
        "Built for placement practice: aptitude, technical, and psychometric testing with "
        "database-backed answers, analytics, and ranking."
    )


if __name__ == "__main__":
    main()
