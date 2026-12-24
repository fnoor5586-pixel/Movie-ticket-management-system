
import sqlite3
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "movie_booking.db"


def get_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_table():
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                movie_name TEXT NOT NULL,
                movie_time TEXT NOT NULL,
                tickets INTEGER NOT NULL,
                total_bill INTEGER NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS seats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_name TEXT NOT NULL,
                movie_time TEXT NOT NULL,
                seat_number TEXT NOT NULL,
                booking_id INTEGER NOT NULL,
                UNIQUE(movie_name, movie_time, seat_number),
                FOREIGN KEY (booking_id)
                    REFERENCES bookings(id)
                    ON DELETE CASCADE
            )
        """)

        cursor.execute("PRAGMA table_info(bookings)")
        columns = [column[1] for column in cursor.fetchall()]

        if "created_at" not in columns:
            cursor.execute("""
                ALTER TABLE bookings
                ADD COLUMN created_at TEXT
            """)

            cursor.execute("""
                UPDATE bookings
                SET created_at = ?
                WHERE created_at IS NULL
            """, (
                datetime.now().strftime("%d %b %Y, %I:%M %p"),
            ))

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_seats_booking
            ON seats(booking_id)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_seats_show
            ON seats(movie_name, movie_time)
        """)


def save_booking(customer, movie, time, tickets, total, seat_numbers):
    customer = customer.strip()
    seat_numbers = list(seat_numbers)

    if not customer or not seat_numbers:
        return None

    if tickets != len(seat_numbers):
        return None

    try:
        with get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO bookings (
                    customer_name, movie_name, movie_time,
                    tickets, total_bill, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                customer,
                movie,
                time,
                tickets,
                total,
                datetime.now().strftime("%d %b %Y, %I:%M %p")
            ))

            booking_id = cursor.lastrowid

            for seat in seat_numbers:
                cursor.execute("""
                    INSERT INTO seats (
                        movie_name, movie_time, seat_number, booking_id
                    )
                    VALUES (?, ?, ?, ?)
                """, (movie, time, seat, booking_id))

            return booking_id

    except sqlite3.IntegrityError:
        return None


def get_bookings():
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, customer_name, movie_name, movie_time,
                   tickets, total_bill, created_at
            FROM bookings
            ORDER BY id DESC
        """)

        return cursor.fetchall()


def get_booking_seats(booking_id):
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT seat_number
            FROM seats
            WHERE booking_id = ?
            ORDER BY id
        """, (booking_id,))

        return [row[0] for row in cursor.fetchall()]


def get_booked_seats(movie, time):
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT seat_number
            FROM seats
            WHERE movie_name = ? AND movie_time = ?
        """, (movie, time))

        return [row[0] for row in cursor.fetchall()]


def cancel_booking(booking_id):
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM seats
            WHERE booking_id = ?
        """, (booking_id,))

        cursor.execute("""
            DELETE FROM bookings
            WHERE id = ?
        """, (booking_id,))

        return cursor.rowcount
