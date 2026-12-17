"""
SweepSage Unified Backend & Database Engine
FastAPI REST API with SQLite persistent storage.
Compatible with Vercel Serverless, Local Python, and production deployments.
"""
from fastapi import FastAPI, HTTPException, Request, Depends, status
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import sqlite3
import json
import os
import shutil
import random
import string
import hashlib
import hmac
import re
import secrets
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Any, List

app = FastAPI(
    title="SweepSage Unified API & Database",
    version="3.0.0",
    description="Unified API & SQLite Database for SweepSage Customer Bookings, Catalog, Travel CRM & Invoices"
)

# Enable CORS for frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Attach baseline defensive HTTP security headers to all responses."""
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response

# Database path resolution
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env if present
def load_dotenv():
    env_file = BASE_DIR / ".env"
    if env_file.exists():
        try:
            with open(env_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        k, v = line.split("=", 1)
                        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
        except Exception as e:
            print(f"Notice loading .env: {e}")

load_dotenv()

# Custom DB path from environment variable, or Vercel /tmp, or root sweepsage.db
if os.environ.get("SWEEPSAGE_DB_PATH"):
    DB_PATH = Path(os.environ["SWEEPSAGE_DB_PATH"])
elif os.environ.get("VERCEL"):
    DB_PATH = Path("/tmp/sweepsage.db")
    # If initial database exists in repository, copy to /tmp on cold start
    seed_db = BASE_DIR / "sweepsage.db"
    if seed_db.exists() and not DB_PATH.exists():
        try:
            shutil.copy2(str(seed_db), str(DB_PATH))
        except Exception as e:
            print(f"Warning: could not copy seed db to /tmp: {e}")
else:
    DB_PATH = BASE_DIR / "sweepsage.db"


def get_db_connection():
    """Create thread-safe SQLite database connection."""
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def run_migrations(conn):
    """Safely apply migrations to SQLite tables if columns are missing."""
    cur = conn.cursor()

    # Check bookings table columns
    cur.execute("PRAGMA table_info(bookings);")
    existing_cols = {row["name"] for row in cur.fetchall()}

    needed_cols = {
        "booking_date": "TEXT",
        "booking_time": "TEXT",
        "event_id": "TEXT",
        "event_name": "TEXT",
        "details_json": "TEXT",
        "creator": "TEXT",
        "email_sent": "INTEGER DEFAULT 0",
        "email_sent_at": "TEXT",
        "updated_at": "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
    }

    for col_name, col_type in needed_cols.items():
        if col_name not in existing_cols:
            try:
                cur.execute(f"ALTER TABLE bookings ADD COLUMN {col_name} {col_type};")
                print(f"Migration: Added column '{col_name}' to bookings table.")
            except Exception as e:
                print(f"Notice during migration of bookings.{col_name}: {e}")

    # Check email_notifications table columns
    try:
        cur.execute("PRAGMA table_info(email_notifications);")
        existing_notif_cols = {row["name"] for row in cur.fetchall()}
        needed_notif_cols = {
            "provider": "TEXT DEFAULT 'SMTP'",
            "retry_count": "INTEGER DEFAULT 0",
            "html_body": "TEXT"
        }
        for col_name, col_type in needed_notif_cols.items():
            if col_name not in existing_notif_cols:
                try:
                    cur.execute(f"ALTER TABLE email_notifications ADD COLUMN {col_name} {col_type};")
                    print(f"Migration: Added column '{col_name}' to email_notifications table.")
                except Exception as e:
                    print(f"Notice during migration of email_notifications.{col_name}: {e}")
    except Exception:
        pass

    # Check admin_users table columns
    try:
        cur.execute("PRAGMA table_info(admin_users);")
        existing_admin_cols = {row["name"] for row in cur.fetchall()}
        for col_name, col_type in {
            "phone": "TEXT",
            "approval_token": "TEXT",
            "approved_by": "TEXT",
            "reset_token": "TEXT",
            "reset_expires_at": "TEXT"
        }.items():
            if col_name not in existing_admin_cols:
                cur.execute(f"ALTER TABLE admin_users ADD COLUMN {col_name} {col_type};")
    except Exception:
        pass

    conn.commit()


def init_db():
    """Initialize SQLite database tables for CRM, Destinations, Catalog, and Bookings."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        # 1. Travel CRM Invoices & Itineraries
        cur.execute("""
        CREATE TABLE IF NOT EXISTS crm_invoices (
            id TEXT PRIMARY KEY,
            status TEXT DEFAULT 'Quotation Generated',
            client_name TEXT,
            client_phone TEXT,
            client_email TEXT,
            client_address TEXT,
            destination TEXT,
            trip_title TEXT,
            duration TEXT,
            start_date TEXT,
            end_date TEXT,
            travel_dates TEXT,
            adults INTEGER DEFAULT 2,
            children INTEGER DEFAULT 0,
            infants INTEGER DEFAULT 0,
            rooms INTEGER DEFAULT 1,
            guests_summary TEXT,
            hotel_category TEXT,
            meal_plan TEXT,
            hotel_names TEXT,
            vehicle_type TEXT,
            cab_scope TEXT,
            flight_status TEXT,
            itinerary_json TEXT,
            inclusions_json TEXT,
            exclusions_json TEXT,
            special_notes TEXT,
            advance_required TEXT,
            payment_terms TEXT,
            subtotal REAL DEFAULT 0,
            tax_percent REAL DEFAULT 5,
            tax_amount REAL DEFAULT 0,
            grand_total REAL DEFAULT 0,
            created_date TEXT,
            created_by TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 2. Travel Destinations & Catalog Packages
        cur.execute("""
        CREATE TABLE IF NOT EXISTS travel_destinations (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            tag TEXT,
            duration TEXT,
            price TEXT,
            image TEXT,
            overview TEXT,
            itinerary_json TEXT,
            inclusions_json TEXT,
            active INTEGER DEFAULT 1,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 3. Customer Bookings Table
        cur.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reference TEXT UNIQUE NOT NULL,
            service TEXT NOT NULL,
            event_id TEXT,
            event_name TEXT,
            package_name TEXT,
            customer_name TEXT NOT NULL,
            customer_phone TEXT NOT NULL,
            customer_email TEXT,
            location TEXT,
            booking_date TEXT,
            booking_time TEXT,
            price TEXT,
            status TEXT DEFAULT 'CONFIRMED',
            notes TEXT,
            creator TEXT,
            details_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 4. Registered CRM Coordinator Emails
        cur.execute("""
        CREATE TABLE IF NOT EXISTS crm_coordinators (
            email TEXT PRIMARY KEY,
            role TEXT DEFAULT 'Coordinator',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 5. Global Site Catalog (Photography, Salon Config, Travel Packages)
        cur.execute("""
        CREATE TABLE IF NOT EXISTS site_catalog (
            id TEXT PRIMARY KEY,
            catalog_json TEXT,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 6. Email Notifications Log Table
        cur.execute("""
        CREATE TABLE IF NOT EXISTS email_notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reference TEXT,
            recipient TEXT,
            subject TEXT,
            status TEXT,
            error TEXT,
            provider TEXT DEFAULT 'SMTP',
            retry_count INTEGER DEFAULT 0,
            html_body TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 7. Admin Users & Sessions Tables
        cur.execute("""
        CREATE TABLE IF NOT EXISTS admin_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            phone TEXT,
            role TEXT DEFAULT 'Admin',
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            active INTEGER DEFAULT 1,
            approval_token TEXT,
            approved_by TEXT,
            reset_token TEXT,
            reset_expires_at TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS admin_sessions (
            token TEXT PRIMARY KEY,
            email TEXT NOT NULL,
            name TEXT,
            role TEXT DEFAULT 'Admin',
            expires_at TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 8. Field Creators Roster Table
        cur.execute("""
        CREATE TABLE IF NOT EXISTS creators (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            category TEXT DEFAULT 'photographer',
            hub TEXT DEFAULT 'Delhi NCR',
            phone TEXT,
            upi TEXT,
            gear TEXT,
            rating REAL DEFAULT 5.0,
            shoots INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Standby • Ready',
            img TEXT,
            active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 9. VIP Members / Patrons Table
        cur.execute("""
        CREATE TABLE IF NOT EXISTS vip_members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            tier TEXT DEFAULT 'Gold Concierge',
            hub TEXT DEFAULT 'Delhi NCR',
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # 10. Creator Payouts Ledger Table
        cur.execute("""
        CREATE TABLE IF NOT EXISTS payouts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            creator_name TEXT NOT NULL,
            creator_id INTEGER,
            amount REAL NOT NULL DEFAULT 0,
            shoots_label TEXT,
            upi TEXT,
            status TEXT DEFAULT 'Pending Release',
            reference TEXT,
            released_at TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # Run schema migrations for any existing tables
        run_migrations(conn)

        # Seed founder email if empty
        cur.execute("INSERT OR IGNORE INTO crm_coordinators (email, role) VALUES ('dubeyutkarsh461@gmail.com', 'Founder');")

        # Seed single authorized Founder admin account (dubeyutkarsh461@gmail.com)
        default_pw = os.environ.get("ADMIN_PASSWORD", "Udubey@123")
        cur.execute("SELECT id FROM admin_users WHERE email = ?;", ("dubeyutkarsh461@gmail.com",))
        if not cur.fetchone():
            salt = secrets.token_hex(16)
            pw_hash = hashlib.pbkdf2_hmac("sha256", default_pw.encode("utf-8"), salt.encode("utf-8"), 100000).hex()
            cur.execute(
                "INSERT INTO admin_users (email, name, phone, role, password_hash, salt, active) VALUES (?, ?, ?, ?, ?, ?, 1);",
                ("dubeyutkarsh461@gmail.com", "Utkarsh Dubey", "+91 9555826615", "Founder", pw_hash, salt)
            )

        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Database init notice: {e}")


# Initialize database schema and tables
init_db()


# -------------------------------------------------------------
# AUTHENTICATION & SESSION HELPERS
# -------------------------------------------------------------

def hash_password(password: str, salt: Optional[str] = None) -> tuple:
    """Hash a password using PBKDF2-HMAC-SHA256."""
    if not salt:
        salt = secrets.token_hex(16)
    pw_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000).hex()
    return pw_hash, salt


def verify_password(password: str, stored_hash: str, salt: str) -> bool:
    """Constant-time verification of PBKDF2-HMAC-SHA256 password hash."""
    computed = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000).hex()
    return hmac.compare_digest(computed, stored_hash)


_DUMMY_PW_HASH, _DUMMY_PW_SALT = hash_password("dummy-timing-guard-placeholder")
_AUTH_ATTEMPTS: Dict[str, List[float]] = {}
_AUTH_LOCK = threading.Lock()
AUTH_MAX_ATTEMPTS = 5
AUTH_WINDOW_SECONDS = 900  # 15 minutes
_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def hash_session_token(token: str) -> str:
    """Hash raw bearer/cookie session token with SHA-256 before storing or querying DB."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def get_client_ip(request: Request) -> str:
    """Extract best-effort client IP for rate limiting."""
    forwarded = (request.headers.get("x-forwarded-for") or "").split(",")[0].strip()
    return forwarded or (request.client.host if request.client else "unknown")


def check_auth_rate_limit(key: str) -> None:
    """Raise 429 if failed auth attempts exceed AUTH_MAX_ATTEMPTS within AUTH_WINDOW_SECONDS."""
    now = time.time()
    with _AUTH_LOCK:
        recent = [ts for ts in _AUTH_ATTEMPTS.get(key, []) if now - ts < AUTH_WINDOW_SECONDS]
        _AUTH_ATTEMPTS[key] = recent
        if len(recent) >= AUTH_MAX_ATTEMPTS:
            retry_after = max(1, int(AUTH_WINDOW_SECONDS - (now - recent[0])))
            mins = max(1, (retry_after + 59) // 60)
            raise HTTPException(
                status_code=429,
                detail=f"Too many failed attempts. Please wait {mins} minute(s) before trying again.",
                headers={"Retry-After": str(retry_after)}
            )


def record_auth_failure(key: str) -> None:
    now = time.time()
    with _AUTH_LOCK:
        recent = [ts for ts in _AUTH_ATTEMPTS.get(key, []) if now - ts < AUTH_WINDOW_SECONDS]
        recent.append(now)
        _AUTH_ATTEMPTS[key] = recent


def clear_auth_failures(key: str) -> None:
    with _AUTH_LOCK:
        _AUTH_ATTEMPTS.pop(key, None)


def validate_email_format(email: str) -> bool:
    return bool(_EMAIL_RE.match(email or ""))


def validate_password_strength(password: str) -> Optional[str]:
    """Return an error string if password does not meet security policy, else None."""
    if len(password) < 8:
        return "Password must be at least 8 characters long."
    if not any(c.isupper() for c in password) or not any(c.islower() for c in password) or not any(c.isdigit() for c in password):
        return "Password must include uppercase, lowercase, and at least one number."
    return None


def get_current_admin(request: Request) -> Optional[Dict[str, Any]]:
    """Extract and validate admin session token (SHA-256 hashed in DB) and active user status."""
    token = None
    auth_header = request.headers.get("Authorization") or ""
    if auth_header.lower().startswith("bearer "):
        token = auth_header[7:].strip()
    if not token:
        token = request.cookies.get("ss_admin_session")
    if not token:
        return None

    token_hash = hash_session_token(token)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT s.token, s.email, s.name, s.role, s.expires_at, u.active
        FROM admin_sessions s
        JOIN admin_users u ON LOWER(s.email) = LOWER(u.email)
        WHERE s.token = ?;
        """,
        (token_hash,)
    )
    row = cur.fetchone()
    if not row or not row["active"]:
        if row:
            cur.execute("DELETE FROM admin_sessions WHERE token = ?;", (token_hash,))
            conn.commit()
        conn.close()
        return None

    try:
        expires_at = datetime.fromisoformat(row["expires_at"])
        if datetime.utcnow() > expires_at:
            cur.execute("DELETE FROM admin_sessions WHERE token = ?;", (token_hash,))
            conn.commit()
            conn.close()
            return None
    except Exception:
        conn.close()
        return None

    conn.close()
    return {"token_hash": row["token"], "email": row["email"], "name": row["name"], "role": row["role"]}


def require_admin(request: Request) -> Dict[str, Any]:
    """Enforce valid admin session for protected endpoints."""
    admin = get_current_admin(request)
    if not admin:
        raise HTTPException(status_code=401, detail="Admin authentication required. Please log in.")
    return admin


# -------------------------------------------------------------
# EMAIL NOTIFICATION ENGINE (SMTP & AUDIT LOG)
# -------------------------------------------------------------

def send_booking_email_notification(booking: Dict[str, Any], force_retry: bool = False) -> Dict[str, Any]:
    """
    Dispatches professional HTML & plain text email notifications to sweepsage27@gmail.com
    (and dubeyutkarsh461@gmail.com / customer) whenever an order is successfully placed.
    Supports SMTP (Gmail), Resend API, and SendGrid API with full idempotency and error logging.
    """
    ref = booking.get("reference") or "SS-BOOKING"
    service = str(booking.get("service") or "Experience").capitalize()
    pkg_name = booking.get("package_name") or booking.get("event_name") or "Signature Specialist Service"
    cust_name = str(booking.get("customer_name") or booking.get("name") or "Valued Client").strip()
    cust_phone = str(booking.get("customer_phone") or booking.get("phone") or "Not provided").strip()
    cust_email = str(booking.get("customer_email") or booking.get("email") or "").strip()
    loc = str(booking.get("location") or booking.get("address") or "To be confirmed").strip()
    price = str(booking.get("price") or "Pay on Arrival").strip()
    booking_date = str(booking.get("booking_date") or booking.get("date") or datetime.utcnow().strftime("%Y-%m-%d")).strip()
    event_date = str(booking.get("event_date") or (booking.get("details") or {}).get("event_date") or booking_date).strip()
    payment_status = str(booking.get("payment_status") or "Confirmed (Pay on Arrival)").strip()
    payment_method = str(booking.get("payment_method") or "Pay on Arrival (UPI / Cash)").strip()
    notes = str(booking.get("notes") or booking.get("message") or "Doorstep specialist requested via luxury instant booking concierge").strip()
    order_timestamp = str(booking.get("created_at") or datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")).strip()

    # Admin recipients
    admin_emails_env = os.environ.get("ADMIN_NOTIFY_EMAILS", "sweepsage27@gmail.com,dubeyutkarsh461@gmail.com")
    recipients = [e.strip() for e in admin_emails_env.split(",") if e.strip()]
    if "sweepsage27@gmail.com" not in recipients:
        recipients.insert(0, "sweepsage27@gmail.com")
    if cust_email and cust_email not in recipients and "@" in cust_email:
        recipients.append(cust_email)

    # -------------------------------------------------------------
    # IDEMPOTENCY CHECK: Send only once per order unless forced retry
    # -------------------------------------------------------------
    if not force_retry:
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("SELECT id FROM email_notifications WHERE reference = ? AND status = 'SENT' LIMIT 1;", (ref,))
            sent_already = cur.fetchone()
            conn.close()
            if sent_already:
                print(f"[Email Engine] Order #{ref} email was already sent. Skipping duplicate delivery.")
                return {
                    "success": True,
                    "status": "ALREADY_SENT",
                    "reference": ref,
                    "recipients": recipients,
                    "message": "Email already sent for this order (idempotency guard)."
                }
        except Exception as check_err:
            print(f"[Email Engine] Notice during idempotency check: {check_err}")

    # Dashboard Direct URL
    base_site = os.environ.get("SITE_URL", "https://sweepsage.com").rstrip("/")
    dashboard_url = f"{base_site}/dashboard.html?order={ref}"

    subject = f"⚡ New Order Received: #{ref} — {pkg_name} ({price})"

    html_content = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>New Order Received — #{ref}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; background-color: #08090d; margin: 0; padding: 24px; color: #ffffff; }}
    .container {{ max-width: 580px; margin: 0 auto; background: #0f1118; border: 1px solid rgba(255,255,255,0.1); border-radius: 20px; overflow: hidden; box-shadow: 0 20px 50px rgba(0,0,0,0.8); }}
    .header {{ background: linear-gradient(135deg, #181924, #0f1118); padding: 32px 28px 24px; text-align: center; border-bottom: 1px solid rgba(255,255,255,0.08); }}
    .badge {{ display: inline-block; padding: 5px 14px; border-radius: 999px; background: rgba(252,94,104,0.15); border: 1px solid rgba(252,94,104,0.35); color: #fc5e68; font-size: 11px; font-weight: 800; letter-spacing: 0.12em; text-transform: uppercase; margin-bottom: 12px; }}
    .heading {{ font-size: 26px; font-weight: 800; margin: 0 0 6px; color: #ffffff; letter-spacing: -0.02em; }}
    .subheading {{ font-size: 13.5px; color: #94a3b8; margin: 0; }}
    .banner {{ background: linear-gradient(135deg, rgba(252,94,104,0.12), rgba(255,116,120,0.06)); border: 1px solid rgba(252,94,104,0.25); border-radius: 14px; margin: 24px 24px 16px; padding: 18px 20px; display: flex; justify-content: space-between; align-items: center; }}
    .banner-pkg {{ font-size: 16px; font-weight: 800; color: #ffffff; }}
    .banner-svc {{ font-size: 12px; color: #94a3b8; margin-top: 2px; }}
    .banner-price {{ text-align: right; }}
    .banner-amt {{ font-size: 22px; font-weight: 800; color: #fc5e68; display: block; }}
    .banner-due {{ font-size: 10px; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.05em; }}
    .content {{ padding: 0 24px 24px; }}
    .table-box {{ width: 100%; border-collapse: collapse; margin-top: 8px; }}
    .table-row {{ border-bottom: 1px solid rgba(255,255,255,0.06); }}
    .table-cell-label {{ padding: 10px 0; font-size: 11px; font-weight: 700; color: #64748b; text-transform: uppercase; letter-spacing: 0.06em; width: 38%; vertical-align: top; }}
    .table-cell-val {{ padding: 10px 0; font-size: 13.5px; font-weight: 600; color: #ffffff; text-align: right; vertical-align: top; }}
    .table-cell-val strong {{ color: #fc5e68; }}
    .btn {{ display: block; text-align: center; background: linear-gradient(135deg, #fc5e68 0%, #ff7478 100%); color: #ffffff !important; text-decoration: none; font-weight: 700; font-size: 15px; padding: 14px 28px; border-radius: 12px; margin-top: 24px; box-shadow: 0 8px 24px rgba(252,94,104,0.38); }}
    .footer {{ text-align: center; padding: 20px; font-size: 11.5px; color: #64748b; border-top: 1px solid rgba(255,255,255,0.06); }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <span class="badge">SWEEPSAGE SIGNATURE CONCIERGE</span>
      <h1 class="heading">New Order Received!</h1>
      <p class="subheading">Booking ID: <strong style="color: #fc5e68; font-family: monospace; font-size: 15px;">#{ref}</strong></p>
    </div>

    <!-- Highlighted Amount & Package Banner -->
    <div class="banner">
      <div>
        <div class="banner-pkg">{pkg_name}</div>
        <div class="banner-svc">{service} Specialist Dispatch</div>
      </div>
      <div class="banner-price">
        <span class="banner-amt">{price}</span>
        <span class="banner-due">All Inclusive</span>
      </div>
    </div>

    <div class="content">
      <table class="table-box">
        <tr class="table-row">
          <td class="table-cell-label">Order / Booking ID</td>
          <td class="table-cell-val"><strong>#{ref}</strong></td>
        </tr>
        <tr class="table-row">
          <td class="table-cell-label">Customer Name</td>
          <td class="table-cell-val">{cust_name}</td>
        </tr>
        <tr class="table-row">
          <td class="table-cell-label">Customer Phone</td>
          <td class="table-cell-val"><a href="tel:{cust_phone}" style="color: #38bdf8; text-decoration: none;">{cust_phone}</a></td>
        </tr>
        <tr class="table-row">
          <td class="table-cell-label">Customer Email</td>
          <td class="table-cell-val">{cust_email or "Not specified"}</td>
        </tr>
        <tr class="table-row">
          <td class="table-cell-label">Service &amp; Package</td>
          <td class="table-cell-val">{pkg_name} ({service})</td>
        </tr>
        <tr class="table-row">
          <td class="table-cell-label">Order Amount</td>
          <td class="table-cell-val"><strong style="color: #fc5e68; font-size: 15px;">{price}</strong></td>
        </tr>
        <tr class="table-row">
          <td class="table-cell-label">Payment Status</td>
          <td class="table-cell-val"><span style="color: #4ade80;">● {payment_status}</span></td>
        </tr>
        <tr class="table-row">
          <td class="table-cell-label">Payment Method</td>
          <td class="table-cell-val">{payment_method}</td>
        </tr>
        <tr class="table-row">
          <td class="table-cell-label">Booking Date</td>
          <td class="table-cell-val">{booking_date}</td>
        </tr>
        <tr class="table-row">
          <td class="table-cell-label">Event Date</td>
          <td class="table-cell-val">{event_date}</td>
        </tr>
        <tr class="table-row">
          <td class="table-cell-label">Event Location</td>
          <td class="table-cell-val" style="max-width: 280px;">{loc}</td>
        </tr>
        <tr class="table-row">
          <td class="table-cell-label">Customer Notes</td>
          <td class="table-cell-val">{notes}</td>
        </tr>
        <tr class="table-row">
          <td class="table-cell-label">Order Timestamp</td>
          <td class="table-cell-val" style="font-size: 12px; color: #94a3b8;">{order_timestamp}</td>
        </tr>
      </table>

      <a href="{dashboard_url}" class="btn">Open Order in Admin Dashboard ↗</a>
    </div>

    <div class="footer">
      &copy; {datetime.utcnow().year} SweepSage Technologies Pvt. Ltd. Instant Doorstep Specialist Dispatch.
      <br>Recipient: {", ".join(recipients)}
    </div>
  </div>
</body>
</html>"""

    plain_content = f"""==================================================
SWEEPSAGE LUXURY CONCIERGE — NEW ORDER RECEIVED!
==================================================
Order / Booking ID : #{ref}
Order Timestamp    : {order_timestamp}

ORDER & PACKAGE DETAILS:
Service & Package  : {pkg_name} ({service})
Order Amount       : {price}
Payment Status     : {payment_status}
Payment Method     : {payment_method}

CUSTOMER DETAILS:
Customer Name      : {cust_name}
Customer Phone     : {cust_phone}
Customer Email     : {cust_email or 'Not specified'}
Event Location     : {loc}
Booking Date       : {booking_date}
Event Date         : {event_date}

Additional Notes   : {notes}
==================================================
Open in Admin Dashboard: {dashboard_url}
=================================================="""

    status_str = "LOGGED"
    err_str = None
    provider_str = "AUDIT_LOG"

    # 1. Option A: Resend API (if configured in .env)
    resend_api_key = os.environ.get("RESEND_API_KEY", "").strip()
    if resend_api_key:
        provider_str = "RESEND"
        try:
            import urllib.request
            req_data = json.dumps({
                "from": os.environ.get("EMAIL_FROM", "SweepSage Concierge <onboarding@resend.dev>"),
                "to": recipients,
                "subject": subject,
                "html": html_content,
                "text": plain_content
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api.resend.com/emails",
                data=req_data,
                headers={
                    "Authorization": f"Bearer {resend_api_key}",
                    "Content-Type": "application/json",
                    "User-Agent": "SweepSage-Backend/3.0"
                }
            )
            with urllib.request.urlopen(req, timeout=12) as resp:
                status_str = "SENT"
                print(f"[Email Engine / Resend] Successfully dispatched #{ref} to {recipients}")
        except Exception as e:
            status_str = "FAILED"
            err_str = f"Resend API error: {str(e)}"
            print(f"[Email Engine / Resend] Warning: {err_str}")

    # 2. Option B: SendGrid API (if configured and not yet sent)
    sendgrid_api_key = os.environ.get("SENDGRID_API_KEY", "").strip()
    if status_str != "SENT" and sendgrid_api_key:
        provider_str = "SENDGRID"
        try:
            import urllib.request
            sg_data = json.dumps({
                "personalizations": [{"to": [{"email": r} for r in recipients]}],
                "from": {"email": os.environ.get("EMAIL_FROM", "no-reply@sweepsage.com"), "name": "SweepSage Concierge"},
                "subject": subject,
                "content": [
                    {"type": "text/plain", "value": plain_content},
                    {"type": "text/html", "value": html_content}
                ]
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api.sendgrid.com/v3/mail/send",
                data=sg_data,
                headers={
                    "Authorization": f"Bearer {sendgrid_api_key}",
                    "Content-Type": "application/json",
                    "User-Agent": "SweepSage-Backend/3.0"
                }
            )
            with urllib.request.urlopen(req, timeout=12) as resp:
                status_str = "SENT"
                print(f"[Email Engine / SendGrid] Successfully dispatched #{ref} to {recipients}")
        except Exception as e:
            status_str = "FAILED"
            err_str = f"SendGrid API error: {str(e)}"
            print(f"[Email Engine / SendGrid] Warning: {err_str}")

    # 3. Option C: SMTP / Gmail SMTP (if configured and not yet sent)
    smtp_user = os.environ.get("SMTP_USER", "").strip()
    smtp_pass = os.environ.get("SMTP_PASSWORD", os.environ.get("GMAIL_APP_PASSWORD", "")).strip()
    if status_str != "SENT" and smtp_user and smtp_pass:
        provider_str = "SMTP"
        smtp_host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
        smtp_port = int(os.environ.get("SMTP_PORT", "587"))
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart

            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"SweepSage Luxury Dispatch <{smtp_user}>"
            msg["To"] = ", ".join(recipients)

            msg.attach(MIMEText(plain_content, "plain", "utf-8"))
            msg.attach(MIMEText(html_content, "html", "utf-8"))

            with smtplib.SMTP(smtp_host, smtp_port, timeout=12) as server:
                server.ehlo()
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.sendmail(smtp_user, recipients, msg.as_string())

            status_str = "SENT"
            err_str = None
            print(f"[Email Engine / SMTP] Successfully sent order #{ref} notification to {recipients} via {smtp_host}")
        except Exception as e:
            status_str = "FAILED"
            err_str = f"SMTP error ({smtp_host}): {str(e)}"
            print(f"[Email Engine / SMTP] Warning: {err_str}")

    # 4. Fallback / Pending Configuration
    if status_str not in ("SENT", "FAILED"):
        status_str = "LOGGED_PENDING_CREDENTIALS"
        err_str = "No SMTP_PASSWORD, RESEND_API_KEY, or SENDGRID_API_KEY configured in .env."
        provider_str = "AUDIT_LOG"
        print(f"[Email Engine] Order #{ref} notification logged for: {recipients} (Awaiting credentials in .env)")

    # Record in SQLite email_notifications audit table
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
        INSERT INTO email_notifications (reference, recipient, subject, status, error, provider, html_body, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP);
        """, (ref, ", ".join(recipients), subject, status_str, err_str, provider_str, html_content))

        if status_str == "SENT":
            cur.execute("UPDATE bookings SET email_sent = 1, email_sent_at = CURRENT_TIMESTAMP WHERE reference = ?;", (ref,))

        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Notice logging email notification: {e}")

    return {
        "success": status_str in ("SENT", "LOGGED_PENDING_CREDENTIALS"),
        "status": status_str,
        "provider": provider_str,
        "reference": ref,
        "recipients": recipients,
        "error": err_str
    }


# -------------------------------------------------------------
# SYSTEM & HEALTH
# -------------------------------------------------------------

@app.get("/api/health")
def health_check():
    """Health check endpoint showing active SQLite database connection."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM bookings;")
    b_count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM crm_invoices;")
    i_count = cur.fetchone()[0]
    conn.close()

    return JSONResponse({
        "status": "healthy",
        "service": "SweepSage Unified Backend",
        "version": "3.0.0",
        "database": "SQLite (Active)",
        "db_path": str(DB_PATH),
        "counts": {
            "bookings": b_count,
            "crm_invoices": i_count
        },
        "time": datetime.utcnow().isoformat() + "Z"
    })


# -------------------------------------------------------------
# CUSTOMER BOOKINGS API
# -------------------------------------------------------------

def generate_booking_reference() -> str:
    """Generate a clean, professional booking reference like SS-20261128-A4K9."""
    date_part = datetime.utcnow().strftime("%Y%m%d")
    rand_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"SS-{date_part}-{rand_part}"


@app.post("/api/bookings", status_code=status.HTTP_201_CREATED)
async def create_booking(request: Request):
    """
    Create a new customer booking in the database.
    Accepts booking details from frontend flows (photography, salon, travel).
    """
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")

    customer_name = (data.get("customer_name") or data.get("name") or "").strip()
    customer_phone = (data.get("customer_phone") or data.get("phone") or "").strip()
    customer_email = (data.get("customer_email") or data.get("email") or "").strip()

    if not customer_name:
        raise HTTPException(status_code=422, detail="Customer name is required")
    if not customer_phone:
        raise HTTPException(status_code=422, detail="Customer phone number is required")

    reference = data.get("reference")
    if not reference or not str(reference).strip():
        reference = generate_booking_reference()
    else:
        reference = str(reference).strip()
        if not reference.startswith("SS-"):
            reference = f"SS-{reference}"

    service = (data.get("service") or "general").strip()
    event_id = data.get("event_id") or ""
    event_name = data.get("event_name") or ""
    package_name = data.get("package_name") or data.get("package") or ""
    price = data.get("price") or ""
    location = data.get("location") or data.get("address") or ""
    booking_date = data.get("booking_date") or data.get("date") or datetime.utcnow().strftime("%Y-%m-%d")
    booking_time = data.get("booking_time") or data.get("time") or ""
    booking_status = data.get("status") or "CONFIRMED"
    notes = data.get("notes") or data.get("message") or ""
    creator = data.get("creator") or "Verified SweepSage Pro"

    details = data.get("details") or {}
    details_json = json.dumps(details) if isinstance(details, (dict, list)) else str(details)

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute("""
        INSERT INTO bookings (
            reference, service, event_id, event_name, package_name, customer_name,
            customer_phone, customer_email, location, booking_date, booking_time,
            price, status, notes, creator, details_json, created_at, updated_at
        ) VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP
        );
        """, (
            reference, service, event_id, event_name, package_name, customer_name,
            customer_phone, customer_email, location, booking_date, booking_time,
            price, booking_status, notes, creator, details_json
        ))
        booking_id = cur.lastrowid
        conn.commit()

        # Fetch created row
        cur.execute("SELECT * FROM bookings WHERE id = ?;", (booking_id,))
        row = cur.fetchone()
        b_dict = dict(row)
        b_dict["details"] = json.loads(b_dict.get("details_json") or "{}")
        conn.close()

        # Send Email Notification to sweepsage27@gmail.com, dubeyutkarsh461@gmail.com and customer
        email_res = None
        try:
            email_res = send_booking_email_notification(b_dict)
            b_dict["email_notification"] = email_res
        except Exception as mail_err:
            print(f"Notice during booking email notification: {mail_err}")

        return JSONResponse({
            "success": True,
            "reference": reference,
            "id": booking_id,
            "booking": b_dict,
            "email_status": email_res.get("status") if email_res else "SKIPPED",
            "message": "Booking successfully saved in SweepSage database and email notification processed."
        }, status_code=status.HTTP_201_CREATED)

    except sqlite3.IntegrityError:
        conn.close()
        # If reference collided, generate a new reference and retry once
        new_ref = generate_booking_reference()
        return await create_booking(request)
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=500, detail=f"Database error while saving booking: {str(e)}")


@app.get("/api/bookings")
def get_bookings(
    service: Optional[str] = None,
    status: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 200,
    offset: int = 0
):
    """
    List bookings with optional filtering by service, status, or search keyword.
    Used by Admin Operations, Dispatch Dashboard, and Customer Tracking.
    """
    conn = get_db_connection()
    cur = conn.cursor()

    query = "SELECT * FROM bookings WHERE 1=1"
    params = []

    if service and service.strip() and service.lower() != "all":
        query += " AND LOWER(service) = ?"
        params.append(service.strip().lower())

    if status and status.strip() and status.lower() != "all":
        query += " AND UPPER(status) = ?"
        params.append(status.strip().upper())

    if search and search.strip():
        q = f"%{search.strip().lower()}%"
        query += " AND (LOWER(customer_name) LIKE ? OR LOWER(customer_phone) LIKE ? OR LOWER(reference) LIKE ? OR LOWER(location) LIKE ? OR LOWER(package_name) LIKE ?)"
        params.extend([q, q, q, q, q])

    # Count total matching
    count_query = query.replace("SELECT *", "SELECT COUNT(*)")
    cur.execute(count_query, params)
    total_count = cur.fetchone()[0]

    # Order and paginate
    query += " ORDER BY id DESC LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()

    result = []
    for r in rows:
        d = dict(r)
        d["details"] = json.loads(d.get("details_json") or "{}")
        result.append(d)

    return JSONResponse({
        "success": True,
        "total": total_count,
        "bookings": result
    })


@app.get("/api/bookings/{reference}")
def get_booking_by_reference(reference: str):
    """Fetch single booking by booking reference code or numerical ID."""
    clean_ref = reference.strip()
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("""
    SELECT * FROM bookings 
    WHERE reference = ? 
       OR reference = ? 
       OR id = ?
    LIMIT 1;
    """, (clean_ref, clean_ref.replace("#", ""), clean_ref))
    row = cur.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail=f"Booking '{reference}' not found")

    d = dict(row)
    d["details"] = json.loads(d.get("details_json") or "{}")
    return JSONResponse({
        "success": True,
        "booking": d
    })


@app.patch("/api/bookings/{reference}")
async def update_booking_status(reference: str, request: Request):
    """
    Update booking status, notes, or assigned creator.
    Used by Admin console for live dispatch updates.
    """
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON")

    clean_ref = reference.strip().replace("#", "")
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM bookings WHERE reference = ? OR id = ?;", (clean_ref, clean_ref))
    row = cur.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Booking not found")

    new_status = data.get("status")
    notes = data.get("notes")
    creator = data.get("creator")
    price = data.get("price")
    location = data.get("location")

    updates = []
    params = []

    if new_status is not None:
        updates.append("status = ?")
        params.append(str(new_status).upper())

    if notes is not None:
        updates.append("notes = ?")
        params.append(str(notes))

    if creator is not None:
        updates.append("creator = ?")
        params.append(str(creator))

    if price is not None:
        updates.append("price = ?")
        params.append(str(price))

    if location is not None:
        updates.append("location = ?")
        params.append(str(location))

    if not updates:
        conn.close()
        return JSONResponse({"success": True, "message": "No changes requested", "booking": dict(row)})

    updates.append("updated_at = CURRENT_TIMESTAMP")
    set_clause = ", ".join(updates)
    params.extend([clean_ref, clean_ref])

    cur.execute(f"UPDATE bookings SET {set_clause} WHERE reference = ? OR id = ?;", params)
    conn.commit()

    cur.execute("SELECT * FROM bookings WHERE reference = ? OR id = ?;", (clean_ref, clean_ref))
    updated_row = cur.fetchone()
    conn.close()

    d = dict(updated_row)
    d["details"] = json.loads(d.get("details_json") or "{}")

    return JSONResponse({
        "success": True,
        "booking": d,
        "message": f"Booking {clean_ref} updated successfully"
    })


@app.delete("/api/bookings/{reference}")
def delete_booking(reference: str, request: Request):
    """Delete a booking from the database (Admin only)."""
    require_admin(request)
    clean_ref = reference.strip().replace("#", "")
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT id FROM bookings WHERE reference = ? OR id = ?;", (clean_ref, clean_ref))
    row = cur.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Booking not found")

    cur.execute("DELETE FROM bookings WHERE reference = ? OR id = ?;", (clean_ref, clean_ref))
    conn.commit()
    conn.close()

    return JSONResponse({
        "success": True,
        "reference": clean_ref,
        "message": "Booking deleted successfully"
    })


@app.post("/api/bookings/clear-all")
def clear_all_bookings(request: Request):
    """Wipe all bookings from SQLite database (Operations / Admin Reset)."""
    require_admin(request)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM bookings;")
    conn.commit()
    conn.close()
    return JSONResponse({
        "success": True,
        "message": "All bookings have been successfully removed from SweepSage database."
    })


@app.get("/api/notifications")
def get_email_notifications(limit: int = 50):
    """Retrieve recent email notification audit logs from SQLite."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM email_notifications ORDER BY id DESC LIMIT ?;", (limit,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return JSONResponse({"success": True, "total": len(rows), "notifications": rows})


@app.get("/api/email-status")
def get_email_engine_status():
    """Returns email provider configuration status (without exposing secrets)."""
    smtp_user = os.environ.get("SMTP_USER", "").strip()
    smtp_pass = bool(os.environ.get("SMTP_PASSWORD", os.environ.get("GMAIL_APP_PASSWORD", "")).strip())
    resend_key = bool(os.environ.get("RESEND_API_KEY", "").strip())
    sendgrid_key = bool(os.environ.get("SENDGRID_API_KEY", "").strip())
    admin_emails = os.environ.get("ADMIN_NOTIFY_EMAILS", "sweepsage27@gmail.com,dubeyutkarsh461@gmail.com")

    providers = []
    if resend_key:
        providers.append("Resend API")
    if sendgrid_key:
        providers.append("SendGrid API")
    if smtp_user and smtp_pass:
        providers.append(f"SMTP ({os.environ.get('SMTP_HOST', 'smtp.gmail.com')})")

    active_provider = providers[0] if providers else "Audit Log (Awaiting credentials in .env)"

    return JSONResponse({
        "success": True,
        "configured": bool(providers),
        "active_provider": active_provider,
        "supported_providers": ["SMTP (Gmail)", "Resend API", "SendGrid API"],
        "target_email": "sweepsage27@gmail.com",
        "admin_recipients": [e.strip() for e in admin_emails.split(",") if e.strip()],
        "smtp_configured": bool(smtp_user and smtp_pass),
        "smtp_user": smtp_user or "sweepsage27@gmail.com",
        "resend_configured": resend_key,
        "sendgrid_configured": sendgrid_key,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    })


@app.post("/api/notifications/{notification_id}/retry")
def retry_email_notification(notification_id: int):
    """Retry sending a specific failed or logged notification by ID."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM email_notifications WHERE id = ?;", (notification_id,))
    notif = cur.fetchone()
    if notif is None:
        conn.close()
        raise HTTPException(status_code=404, detail=f"Notification #{notification_id} not found")

    notif_dict = dict(notif)
    ref = notif_dict.get("reference")

    # Fetch corresponding booking
    cur.execute("SELECT * FROM bookings WHERE reference = ?;", (ref,))
    booking_row = cur.fetchone()
    conn.close()

    if booking_row:
        b_dict = dict(booking_row)
        b_dict["details"] = json.loads(b_dict.get("details_json") or "{}")
        res = send_booking_email_notification(b_dict, force_retry=True)
    else:
        res = send_booking_email_notification({
            "reference": ref,
            "package_name": notif_dict.get("subject", "SweepSage Booking"),
            "customer_email": notif_dict.get("recipient", "")
        }, force_retry=True)

    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("UPDATE email_notifications SET retry_count = COALESCE(retry_count, 0) + 1 WHERE id = ?;", (notification_id,))
        conn.commit()
        conn.close()
    except Exception:
        pass

    return JSONResponse({
        "success": res.get("success", False),
        "notification_id": notification_id,
        "reference": ref,
        "result": res
    })


@app.post("/api/bookings/{reference}/send-email")
def force_send_booking_email(reference: str):
    """Force (re)send email notification for a specific booking reference."""
    clean_ref = reference.strip().replace("#", "")
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM bookings WHERE reference = ? OR id = ?;", (clean_ref, clean_ref))
    row = cur.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail=f"Booking '{reference}' not found")

    b_dict = dict(row)
    b_dict["details"] = json.loads(b_dict.get("details_json") or "{}")

    res = send_booking_email_notification(b_dict, force_retry=True)
    return JSONResponse({
        "success": res.get("success", False),
        "reference": clean_ref,
        "result": res
    })


@app.post("/api/send-email")
async def trigger_email_notification_manual(request: Request):
    """Manually trigger or test email notification for a booking."""
    try:
        data = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")
    result = send_booking_email_notification(data)
    return JSONResponse({"success": True, "result": result})


# -------------------------------------------------------------
# GLOBAL SITE CATALOG API (PHOTOGRAPHY, SALON, TRAVEL)
# -------------------------------------------------------------

@app.get("/api/catalog")
def get_site_catalog():
    """Fetch global site catalog state (Photography services, Salon config, Travel packages) from SQLite."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT catalog_json FROM site_catalog WHERE id = 'main'")
    row = cur.fetchone()
    conn.close()
    if row and row["catalog_json"]:
        try:
            return JSONResponse(json.loads(row["catalog_json"]))
        except Exception:
            pass
    return JSONResponse({})


@app.post("/api/catalog")
@app.put("/api/catalog")
async def save_site_catalog(request: Request):
    """Save or update global site catalog state to SQLite database."""
    data = await request.json()
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO site_catalog (id, catalog_json, updated_at)
    VALUES ('main', ?, CURRENT_TIMESTAMP)
    ON CONFLICT(id) DO UPDATE SET catalog_json = excluded.catalog_json, updated_at = CURRENT_TIMESTAMP;
    """, (json.dumps(data),))
    conn.commit()
    conn.close()
    return JSONResponse({"success": True, "database": "SQLite", "synced": True})


# -------------------------------------------------------------
# CRM INVOICES & ITINERARIES API
# -------------------------------------------------------------

@app.get("/api/crm/invoices")
def get_all_crm_invoices():
    """Fetch all saved Travel CRM invoices and itineraries from SQLite database."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM crm_invoices ORDER BY updated_at DESC")
    rows = cur.fetchall()
    conn.close()

    result = []
    for r in rows:
        d = dict(r)
        d["itinerary"] = json.loads(d.get("itinerary_json") or "[]")
        d["inclusions"] = json.loads(d.get("inclusions_json") or "[]")
        d["exclusions"] = json.loads(d.get("exclusions_json") or "[]")
        result.append(d)
    return JSONResponse(result)


@app.post("/api/crm/invoices")
async def save_crm_invoice(request: Request):
    """Save or update a Travel CRM itinerary & invoice in SQLite database."""
    data = await request.json()
    inv_id = data.get("id")
    if not inv_id:
        raise HTTPException(status_code=400, detail="Invoice ID is required")

    itinerary_json = json.dumps(data.get("itinerary") or [])
    inclusions_json = json.dumps(data.get("inclusions") or [])
    exclusions_json = json.dumps(data.get("exclusions") or [])

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO crm_invoices (
        id, status, client_name, client_phone, client_email, client_address,
        destination, trip_title, duration, start_date, end_date, travel_dates,
        adults, children, infants, rooms, guests_summary, hotel_category, meal_plan,
        hotel_names, vehicle_type, cab_scope, flight_status, itinerary_json,
        inclusions_json, exclusions_json, special_notes, advance_required, payment_terms,
        subtotal, tax_percent, tax_amount, grand_total, created_date, created_by, updated_at
    ) VALUES (
        ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP
    )
    ON CONFLICT(id) DO UPDATE SET
        status = excluded.status,
        client_name = excluded.client_name,
        client_phone = excluded.client_phone,
        client_email = excluded.client_email,
        client_address = excluded.client_address,
        destination = excluded.destination,
        trip_title = excluded.trip_title,
        duration = excluded.duration,
        start_date = excluded.start_date,
        end_date = excluded.end_date,
        travel_dates = excluded.travel_dates,
        adults = excluded.adults,
        children = excluded.children,
        infants = excluded.infants,
        rooms = excluded.rooms,
        guests_summary = excluded.guests_summary,
        hotel_category = excluded.hotel_category,
        meal_plan = excluded.meal_plan,
        hotel_names = excluded.hotel_names,
        vehicle_type = excluded.vehicle_type,
        cab_scope = excluded.cab_scope,
        flight_status = excluded.flight_status,
        itinerary_json = excluded.itinerary_json,
        inclusions_json = excluded.inclusions_json,
        exclusions_json = excluded.exclusions_json,
        special_notes = excluded.special_notes,
        advance_required = excluded.advance_required,
        payment_terms = excluded.payment_terms,
        subtotal = excluded.subtotal,
        tax_percent = excluded.tax_percent,
        tax_amount = excluded.tax_amount,
        grand_total = excluded.grand_total,
        updated_at = CURRENT_TIMESTAMP;
    """, (
        inv_id,
        data.get("status", "Quotation Generated"),
        data.get("clientName", ""),
        data.get("clientPhone", ""),
        data.get("clientEmail", ""),
        data.get("clientAddress", ""),
        data.get("destination", ""),
        data.get("tripTitle", ""),
        data.get("duration", ""),
        data.get("startDate", ""),
        data.get("endDate", ""),
        data.get("travelDates", ""),
        data.get("adults", 2),
        data.get("children", 0),
        data.get("infants", 0),
        data.get("rooms", 1),
        data.get("guestsSummary", ""),
        data.get("hotelCategory", ""),
        data.get("mealPlan", ""),
        data.get("hotelNames", ""),
        data.get("vehicleType", ""),
        data.get("cabScope", ""),
        data.get("flightStatus", ""),
        itinerary_json,
        inclusions_json,
        exclusions_json,
        data.get("specialNotes", ""),
        data.get("advanceRequired", ""),
        data.get("paymentTerms", ""),
        data.get("subtotal", 0),
        data.get("taxPercent", 5),
        data.get("taxAmount", 0),
        data.get("grandTotal", 0),
        data.get("createdDate", ""),
        data.get("createdBy", "dubeyutkarsh461@gmail.com")
    ))
    conn.commit()
    conn.close()
    return JSONResponse({"status": "success", "id": inv_id, "database": "SQLite"})


@app.delete("/api/crm/invoices/{inv_id}")
def delete_crm_invoice(inv_id: str):
    """Delete a CRM invoice from SQLite database."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM crm_invoices WHERE id = ?", (inv_id,))
    conn.commit()
    conn.close()
    return JSONResponse({"status": "deleted", "id": inv_id})


# -------------------------------------------------------------
# CRM COORDINATORS API
# -------------------------------------------------------------

@app.get("/api/crm/coordinators")
def get_coordinators():
    """Fetch list of authorized CRM coordinators."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT email, role, created_at FROM crm_coordinators ORDER BY created_at ASC;")
    rows = cur.fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])


@app.post("/api/crm/coordinators")
async def add_coordinator(request: Request):
    """Authorize a new coordinator email for Travel CRM."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    role = data.get("role") or "Coordinator"

    if not email or "@" not in email:
        raise HTTPException(status_code=400, detail="Valid email address is required")

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO crm_coordinators (email, role) VALUES (?, ?);", (email, role))
    conn.commit()
    conn.close()
    return JSONResponse({"status": "success", "email": email, "role": role})


@app.delete("/api/crm/coordinators/{email}")
def remove_coordinator(email: str):
    """Revoke coordinator access (cannot remove founder)."""
    clean_email = email.strip().lower()
    if clean_email == "dubeyutkarsh461@gmail.com":
        raise HTTPException(status_code=403, detail="Cannot revoke founder coordinator account")

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM crm_coordinators WHERE email = ?;", (clean_email,))
    conn.commit()
    conn.close()
    return JSONResponse({"status": "removed", "email": clean_email})


# -------------------------------------------------------------
# TRAVEL DESTINATIONS & PACKAGES API
# -------------------------------------------------------------

@app.get("/api/travel/destinations")
def get_travel_destinations():
    """Fetch public travel destination packages from SQLite database."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM travel_destinations WHERE active = 1 ORDER BY updated_at DESC")
    rows = cur.fetchall()
    conn.close()

    result = []
    for r in rows:
        d = dict(r)
        d["itinerary"] = json.loads(d.get("itinerary_json") or "[]")
        d["inclusions"] = json.loads(d.get("inclusions_json") or "[]")
        result.append(d)
    return JSONResponse(result)


@app.post("/api/travel/destinations")
async def save_travel_destination(request: Request):
    """Save or update a travel package in SQLite database."""
    data = await request.json()
    dest_id = data.get("id")
    if not dest_id:
        dest_id = "dest_" + datetime.utcnow().strftime("%Y%m%d%H%M%S")

    itinerary_json = json.dumps(data.get("itinerary") or [])
    inclusions_json = json.dumps(data.get("inclusions") or [])

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO travel_destinations (
        id, name, tag, duration, price, image, overview, itinerary_json, inclusions_json, active, updated_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, CURRENT_TIMESTAMP)
    ON CONFLICT(id) DO UPDATE SET
        name = excluded.name,
        tag = excluded.tag,
        duration = excluded.duration,
        price = excluded.price,
        image = excluded.image,
        overview = excluded.overview,
        itinerary_json = excluded.itinerary_json,
        inclusions_json = excluded.inclusions_json,
        active = 1,
        updated_at = CURRENT_TIMESTAMP;
    """, (
        dest_id,
        data.get("name", ""),
        data.get("tag", ""),
        data.get("duration", ""),
        data.get("price", ""),
        data.get("image", ""),
        data.get("overview", ""),
        itinerary_json,
        inclusions_json
    ))
    conn.commit()
    conn.close()
    return JSONResponse({"status": "success", "id": dest_id, "database": "SQLite"})


@app.put("/api/travel/destinations/{dest_id}")
async def update_travel_destination(dest_id: str, request: Request):
    """Update an existing travel package in SQLite database."""
    data = await request.json()
    data["id"] = dest_id
    itinerary_json = json.dumps(data.get("itinerary") or [])
    inclusions_json = json.dumps(data.get("inclusions") or [])

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
    UPDATE travel_destinations SET
        name = COALESCE(?, name),
        tag = COALESCE(?, tag),
        duration = COALESCE(?, duration),
        price = COALESCE(?, price),
        image = COALESCE(?, image),
        overview = COALESCE(?, overview),
        itinerary_json = ?,
        inclusions_json = ?,
        updated_at = CURRENT_TIMESTAMP
    WHERE id = ?;
    """, (
        data.get("name"),
        data.get("tag"),
        data.get("duration"),
        data.get("price"),
        data.get("image"),
        data.get("overview"),
        itinerary_json,
        inclusions_json,
        dest_id
    ))
    conn.commit()
    conn.close()
    return JSONResponse({"status": "success", "id": dest_id})


@app.delete("/api/travel/destinations/{dest_id}")
def delete_travel_destination(dest_id: str):
    """Remove a travel destination from the database."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM travel_destinations WHERE id = ?;", (dest_id,))
    conn.commit()
    conn.close()
    return JSONResponse({"status": "deleted", "id": dest_id})


# -------------------------------------------------------------
# FIELD CREATORS ROSTER CRUD API
# -------------------------------------------------------------

@app.get("/api/creators")
def get_creators():
    """List all field creators from SQLite."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM creators ORDER BY id DESC;")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return JSONResponse({"success": True, "creators": rows})


@app.post("/api/creators", status_code=status.HTTP_201_CREATED)
async def create_creator(request: Request):
    """Onboard a new creator into SQLite."""
    require_admin(request)
    data = await request.json()
    name = (data.get("name") or "").strip()
    role = (data.get("role") or "").strip()
    if not name or not role:
        raise HTTPException(status_code=400, detail="Creator name and role are required.")

    category = (data.get("category") or "photographer").strip().lower()
    hub = (data.get("hub") or "Delhi NCR").strip()
    phone = (data.get("phone") or "").strip()
    upi = (data.get("upi") or "").strip()
    gear = (data.get("gear") or "Pro Studio Kit").strip()
    creator_status = (data.get("status") or "Standby • Ready").strip()
    img = (data.get("img") or "image/founder.png").strip()
    try:
        rating = float(data.get("rating") or 5.0)
    except Exception:
        rating = 5.0
    try:
        shoots = int(data.get("shoots") or 0)
    except Exception:
        shoots = 0

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO creators (name, role, category, hub, phone, upi, gear, rating, shoots, status, img, active)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1);
    """, (name, role, category, hub, phone, upi, gear, rating, shoots, creator_status, img))
    new_id = cur.lastrowid
    conn.commit()
    cur.execute("SELECT * FROM creators WHERE id = ?;", (new_id,))
    creator = dict(cur.fetchone())
    conn.close()
    return JSONResponse({"success": True, "creator": creator}, status_code=201)


@app.patch("/api/creators/{creator_id}")
async def update_creator(creator_id: int, request: Request):
    """Update creator status, hub, or details."""
    require_admin(request)
    data = await request.json()
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM creators WHERE id = ?;", (creator_id,))
    existing = cur.fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Creator not found")

    allowed = ["name", "role", "category", "hub", "phone", "upi", "gear", "status", "rating", "shoots", "active"]
    updates = []
    params = []
    for k in allowed:
        if k in data:
            updates.append(f"{k} = ?")
            params.append(data[k])

    if updates:
        params.append(creator_id)
        cur.execute(f"UPDATE creators SET {', '.join(updates)} WHERE id = ?;", params)
        conn.commit()

    cur.execute("SELECT * FROM creators WHERE id = ?;", (creator_id,))
    updated = dict(cur.fetchone())
    conn.close()
    return JSONResponse({"success": True, "creator": updated})


@app.delete("/api/creators/{creator_id}")
def delete_creator(creator_id: int, request: Request):
    """Delete a creator from SQLite."""
    require_admin(request)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM creators WHERE id = ?;", (creator_id,))
    conn.commit()
    conn.close()
    return JSONResponse({"success": True, "id": creator_id})


# -------------------------------------------------------------
# VIP MEMBERS / PATRONS CRUD API (MERGED WITH REAL BOOKINGS)
# -------------------------------------------------------------

@app.get("/api/vip")
def get_vip_members(search: Optional[str] = None):
    """Return VIP patrons from vip_members enriched with real booking spend & count."""
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM vip_members ORDER BY id DESC;")
    vip_rows = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT customer_name, customer_phone, customer_email, location, price FROM bookings;")
    booking_rows = [dict(r) for r in cur.fetchall()]
    conn.close()

    # Aggregate real customer spend/orders by phone or name
    spend_by_phone = {}
    for b in booking_rows:
        ph = (b.get("customer_phone") or "").strip()
        key = ph[-10:] if len(ph) >= 10 else (b.get("customer_name") or "").strip().lower()
        if not key:
            continue
        digits = "".join(ch for ch in str(b.get("price") or "0") if ch.isdigit())
        amt = int(digits) if digits else 0
        if key not in spend_by_phone:
            spend_by_phone[key] = {"orders": 0, "spend": 0}
        spend_by_phone[key]["orders"] += 1
        spend_by_phone[key]["spend"] += amt

    results = []
    for v in vip_rows:
        ph = (v.get("phone") or "").strip()
        key = ph[-10:] if len(ph) >= 10 else (v.get("name") or "").strip().lower()
        agg = spend_by_phone.get(key, {"orders": 0, "spend": 0})
        v["orders"] = agg["orders"]
        v["spend"] = agg["spend"]
        results.append(v)

    if search:
        q = search.strip().lower()
        results = [
            v for v in results
            if q in (v.get("name") or "").lower()
            or q in (v.get("phone") or "").lower()
            or q in (v.get("hub") or "").lower()
            or q in (v.get("tier") or "").lower()
        ]

    return JSONResponse({"success": True, "vip_members": results})


@app.post("/api/vip", status_code=status.HTTP_201_CREATED)
async def create_vip_member(request: Request):
    """Add a VIP patron to SQLite."""
    require_admin(request)
    data = await request.json()
    name = (data.get("name") or "").strip()
    if not name:
        raise HTTPException(status_code=400, detail="Member name is required.")

    phone = (data.get("phone") or "").strip()
    email = (data.get("email") or "").strip()
    tier = (data.get("tier") or "Gold Concierge").strip()
    hub = (data.get("hub") or "Delhi NCR").strip()
    notes = (data.get("notes") or "").strip()

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO vip_members (name, phone, email, tier, hub, notes)
        VALUES (?, ?, ?, ?, ?, ?);
    """, (name, phone, email, tier, hub, notes))
    new_id = cur.lastrowid
    conn.commit()
    cur.execute("SELECT * FROM vip_members WHERE id = ?;", (new_id,))
    member = dict(cur.fetchone())
    conn.close()
    return JSONResponse({"success": True, "member": member}, status_code=201)


@app.delete("/api/vip/{vip_id}")
def delete_vip_member(vip_id: int, request: Request):
    """Delete a VIP patron from SQLite."""
    require_admin(request)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM vip_members WHERE id = ?;", (vip_id,))
    conn.commit()
    conn.close()
    return JSONResponse({"success": True, "id": vip_id})


# -------------------------------------------------------------
# CREATOR PAYOUTS LEDGER CRUD API
# -------------------------------------------------------------

@app.get("/api/payouts")
def get_payouts(request: Request):
    """List all payouts and real summary metrics."""
    require_admin(request)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM payouts ORDER BY id DESC;")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()

    pending_rows = [r for r in rows if r.get("status") != "Settled & Paid"]
    settled_rows = [r for r in rows if r.get("status") == "Settled & Paid"]
    pending_amount = sum(float(r.get("amount") or 0) for r in pending_rows)
    settled_amount = sum(float(r.get("amount") or 0) for r in settled_rows)
    success_rate = round((len(settled_rows) / len(rows)) * 100, 1) if rows else 100.0

    return JSONResponse({
        "success": True,
        "payouts": rows,
        "summary": {
            "pending_amount": pending_amount,
            "pending_count": len(pending_rows),
            "settled_amount": settled_amount,
            "settled_count": len(settled_rows),
            "success_rate": success_rate
        }
    })


@app.post("/api/payouts", status_code=status.HTTP_201_CREATED)
async def create_payout(request: Request):
    """Record a new creator payout in SQLite."""
    require_admin(request)
    data = await request.json()
    creator_name = (data.get("creator_name") or "").strip()
    if not creator_name:
        raise HTTPException(status_code=400, detail="Creator name is required.")

    try:
        amount = float(data.get("amount") or 0)
    except Exception:
        raise HTTPException(status_code=400, detail="Valid numeric payout amount is required.")

    shoots_label = (data.get("shoots_label") or "1 Booking").strip()
    upi = (data.get("upi") or "").strip()
    payout_status = (data.get("status") or "Pending Release").strip()
    ref = (data.get("reference") or ("PAY-" + secrets.token_hex(3).upper())).strip()

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO payouts (creator_name, amount, shoots_label, upi, status, reference)
        VALUES (?, ?, ?, ?, ?, ?);
    """, (creator_name, amount, shoots_label, upi, payout_status, ref))
    new_id = cur.lastrowid
    conn.commit()
    cur.execute("SELECT * FROM payouts WHERE id = ?;", (new_id,))
    payout = dict(cur.fetchone())
    conn.close()
    return JSONResponse({"success": True, "payout": payout}, status_code=201)


@app.post("/api/payouts/{payout_id}/release")
def release_payout(payout_id: int, request: Request):
    """Mark a single payout as Settled & Paid in SQLite."""
    require_admin(request)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM payouts WHERE id = ?;", (payout_id,))
    if not cur.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Payout not found")

    now_iso = datetime.utcnow().isoformat()
    cur.execute("UPDATE payouts SET status = 'Settled & Paid', released_at = ? WHERE id = ?;", (now_iso, payout_id))
    conn.commit()
    cur.execute("SELECT * FROM payouts WHERE id = ?;", (payout_id,))
    updated = dict(cur.fetchone())
    conn.close()
    return JSONResponse({"success": True, "payout": updated})


@app.post("/api/payouts/release-all")
def release_all_payouts(request: Request):
    """Mark all pending payouts as Settled & Paid in SQLite."""
    require_admin(request)
    conn = get_db_connection()
    cur = conn.cursor()
    now_iso = datetime.utcnow().isoformat()
    cur.execute("UPDATE payouts SET status = 'Settled & Paid', released_at = ? WHERE status != 'Settled & Paid';", (now_iso,))
    affected = cur.rowcount
    conn.commit()
    conn.close()
    return JSONResponse({"success": True, "released_count": affected})


@app.delete("/api/payouts/{payout_id}")
def delete_payout(payout_id: int, request: Request):
    """Delete a payout record from SQLite."""
    require_admin(request)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM payouts WHERE id = ?;", (payout_id,))
    conn.commit()
    conn.close()
    return JSONResponse({"success": True, "id": payout_id})


# -------------------------------------------------------------
# ADMIN AUTHENTICATION, SESSIONS & REAL-TIME STATS
# -------------------------------------------------------------

def send_admin_approval_email(name: str, email: str, role: str, approval_token: str, base_url: str) -> Dict[str, Any]:
    """Send an admin access approval email to sweepsage27@gmail.com with Approve/Reject links."""
    recipient = "sweepsage27@gmail.com"
    approve_url = f"{base_url.rstrip('/')}/api/admin/approve?token={approval_token}"
    reject_url = f"{base_url.rstrip('/')}/api/admin/reject?token={approval_token}"
    subject = f"SweepSage Admin Access Request: {name} ({email})"

    html_content = f"""
    <div style="font-family:'Segoe UI',Arial,sans-serif;max-width:600px;margin:0 auto;background:#ffffff;border:1px solid #e2e8f0;border-radius:16px;overflow:hidden;">
      <div style="background:#0f172a;padding:24px 28px;color:#ffffff;">
        <div style="font-size:11px;font-weight:700;letter-spacing:1.5px;color:#fc5e68;text-transform:uppercase;">SWEEPSAGE ADMIN SECURITY</div>
        <h2 style="margin:6px 0 0;font-size:20px;">New Admin Login ID Request</h2>
      </div>
      <div style="padding:26px 28px;color:#334155;font-size:14px;line-height:1.6;">
        <p style="margin-top:0;">A user has requested an Admin ID for the SweepSage Dashboard. They <strong>cannot log in</strong> until you accept this request.</p>
        <table style="width:100%;border-collapse:collapse;background:#f8fafc;border-radius:10px;margin:16px 0;">
          <tr><td style="padding:10px 14px;font-weight:700;color:#64748b;width:130px;">Name</td><td style="padding:10px 14px;font-weight:700;color:#0f172a;">{name}</td></tr>
          <tr><td style="padding:10px 14px;font-weight:700;color:#64748b;">Email ID</td><td style="padding:10px 14px;color:#0f172a;">{email}</td></tr>
          <tr><td style="padding:10px 14px;font-weight:700;color:#64748b;">Requested Role</td><td style="padding:10px 14px;color:#0f172a;">{role}</td></tr>
        </table>
        <div style="margin:24px 0;text-align:center;">
          <a href="{approve_url}" style="display:inline-block;background:#10b981;color:#ffffff;text-decoration:none;font-weight:700;padding:12px 26px;border-radius:9999px;margin-right:10px;">✅ Accept &amp; Approve Login</a>
          <a href="{reject_url}" style="display:inline-block;background:#ef4444;color:#ffffff;text-decoration:none;font-weight:700;padding:12px 22px;border-radius:9999px;">❌ Reject</a>
        </div>
        <p style="font-size:12px;color:#94a3b8;margin-bottom:0;">If buttons don't work, open this link to approve: {approve_url}</p>
      </div>
    </div>
    """
    plain_content = f"New Admin Request: {name} ({email}) - Role: {role}\nApprove: {approve_url}\nReject: {reject_url}"

    status_str = "PENDING"
    provider_str = "AUDIT_LOG"
    err_str = None

    resend_api_key = os.environ.get("RESEND_API_KEY", "").strip()
    if resend_api_key:
        provider_str = "RESEND"
        try:
            import urllib.request
            req_data = json.dumps({
                "from": os.environ.get("EMAIL_FROM", "SweepSage Concierge <onboarding@resend.dev>"),
                "to": [recipient],
                "subject": subject,
                "html": html_content,
                "text": plain_content
            }).encode("utf-8")
            req = urllib.request.Request(
                "https://api.resend.com/emails",
                data=req_data,
                headers={"Authorization": f"Bearer {resend_api_key}", "Content-Type": "application/json"}
            )
            urllib.request.urlopen(req, timeout=12)
            status_str = "SENT"
        except Exception as e:
            status_str = "FAILED"
            err_str = str(e)

    smtp_user = os.environ.get("SMTP_USER", "").strip()
    smtp_pass = os.environ.get("SMTP_PASSWORD", os.environ.get("GMAIL_APP_PASSWORD", "")).strip()
    if status_str != "SENT" and smtp_user and smtp_pass:
        provider_str = "SMTP"
        smtp_host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
        smtp_port = int(os.environ.get("SMTP_PORT", "587"))
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"SweepSage Security <{smtp_user}>"
            msg["To"] = recipient
            msg.attach(MIMEText(plain_content, "plain", "utf-8"))
            msg.attach(MIMEText(html_content, "html", "utf-8"))
            with smtplib.SMTP(smtp_host, smtp_port, timeout=12) as server:
                server.ehlo()
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.sendmail(smtp_user, [recipient], msg.as_string())
            status_str = "SENT"
            err_str = None
        except Exception as e:
            status_str = "FAILED"
            err_str = str(e)

    if status_str not in ("SENT", "FAILED"):
        status_str = "LOGGED_PENDING_CREDENTIALS"
        err_str = "No SMTP_PASSWORD or RESEND_API_KEY configured in .env."
        print(f"[Admin Approval] Request for {email} logged for {recipient}. Approve URL: {approve_url}")

    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO email_notifications (reference, recipient, subject, status, error, provider, html_body, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """, (f"ADM-{email}", recipient, subject, status_str, err_str, provider_str, html_content, datetime.utcnow().isoformat()))
        conn.commit()
        conn.close()
    except Exception:
        pass

    return {"status": status_str, "provider": provider_str, "approve_url": approve_url}


@app.post("/api/admin/login")
async def admin_login(request: Request):
    """Verify admin email, password & approval status with rate limiting and hashed sessions."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        raise HTTPException(status_code=400, detail="Email and password are required.")
    if not validate_email_format(email):
        raise HTTPException(status_code=400, detail="Please enter a valid email address.")

    rate_key = f"login:{get_client_ip(request)}:{email}"
    check_auth_rate_limit(rate_key)

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM admin_users WHERE email = ?;", (email,))
    user = cur.fetchone()

    if not user:
        # Constant-time dummy check to prevent email enumeration via timing
        verify_password(password, _DUMMY_PW_HASH, _DUMMY_PW_SALT)
        conn.close()
        record_auth_failure(rate_key)
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    if not verify_password(password, user["password_hash"], user["salt"]):
        conn.close()
        record_auth_failure(rate_key)
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    if not user["active"]:
        conn.close()
        raise HTTPException(
            status_code=403,
            detail="Your account is pending approval. Please wait for sweepsage27@gmail.com to accept your request."
        )

    clear_auth_failures(rate_key)
    token = "ss_adm_" + secrets.token_urlsafe(32)
    token_hash = hash_session_token(token)
    expires_at = (datetime.utcnow() + timedelta(hours=24)).isoformat()
    cur.execute(
        "INSERT INTO admin_sessions (token, email, name, role, expires_at) VALUES (?, ?, ?, ?, ?);",
        (token_hash, user["email"], user["name"], user["role"], expires_at)
    )
    conn.commit()
    conn.close()

    resp = JSONResponse({
        "success": True,
        "token": token,
        "email": user["email"],
        "name": user["name"],
        "role": user["role"],
        "message": "Authenticated successfully"
    })
    resp.set_cookie(
        key="ss_admin_session",
        value=token,
        httponly=True,
        samesite="lax",
        secure=(request.url.scheme == "https"),
        path="/",
        max_age=86400
    )
    return resp


@app.post("/api/admin/resend-approval")
async def resend_admin_approval(request: Request):
    """Resend approval request email to sweepsage27@gmail.com for a pending admin ID."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        raise HTTPException(status_code=400, detail="Email is required.")

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, role, active, approval_token FROM admin_users WHERE email = ?;", (email,))
    user = cur.fetchone()
    if not user:
        conn.close()
        raise HTTPException(status_code=404, detail="No pending request found for this email.")
    if user["active"]:
        conn.close()
        return JSONResponse({"success": True, "already_approved": True, "message": "This account is already approved! You can Sign In."})

    token = user["approval_token"] or secrets.token_urlsafe(32)
    cur.execute("UPDATE admin_users SET approval_token = ? WHERE id = ?;", (token, user["id"]))
    conn.commit()
    conn.close()

    base_url = str(request.base_url).rstrip("/")
    email_res = send_admin_approval_email(user["name"], email, user["role"], token, base_url)
    return JSONResponse({
        "success": True,
        "email_status": email_res.get("status"),
        "message": f"Approval request re-sent to sweepsage27@gmail.com for {email}."
    })


@app.post("/api/admin/forgot-password")
async def admin_forgot_password(request: Request):
    """Generate a 6-digit password reset code and email it to sweepsage27@gmail.com & the admin."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    if not email:
        raise HTTPException(status_code=400, detail="Email is required.")

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, email, active FROM admin_users WHERE email = ?;", (email,))
    user = cur.fetchone()
    if not user:
        conn.close()
        raise HTTPException(status_code=404, detail="No admin account found with this email.")

    code = "".join(random.choices(string.digits, k=6))
    expires_at = (datetime.utcnow() + timedelta(minutes=15)).isoformat()
    cur.execute("UPDATE admin_users SET reset_token = ?, reset_expires_at = ? WHERE id = ?;", (code, expires_at, user["id"]))
    conn.commit()
    conn.close()

    subject = f"SweepSage Admin Password Reset Code: {code}"
    html_content = f"""
    <div style="font-family:'Segoe UI',Arial,sans-serif;max-width:520px;margin:0 auto;background:#fff;border:1px solid #e2e8f0;border-radius:16px;padding:28px;">
      <div style="font-size:11px;font-weight:700;color:#fc5e68;letter-spacing:1.2px;text-transform:uppercase;">SWEEPSAGE PASSWORD RESET</div>
      <h2 style="margin:8px 0 12px;color:#0f172a;">Reset Code for {user['name']}</h2>
      <p style="color:#475569;font-size:14px;">Use this 6-digit code within 15 minutes to reset the password for <strong>{email}</strong>:</p>
      <div style="background:#f8fafc;border:1px dashed #cbd5e1;border-radius:12px;padding:16px;text-align:center;font-size:28px;font-weight:800;letter-spacing:6px;color:#0f172a;margin:18px 0;">{code}</div>
      <p style="color:#94a3b8;font-size:12px;margin:0;">If you did not request this, you can safely ignore this email.</p>
    </div>
    """
    recipients = list({email, "sweepsage27@gmail.com"})
    status_str = "PENDING"
    provider_str = "AUDIT_LOG"
    err_str = None

    smtp_user = os.environ.get("SMTP_USER", "").strip()
    smtp_pass = os.environ.get("SMTP_PASSWORD", os.environ.get("GMAIL_APP_PASSWORD", "")).strip()
    if smtp_user and smtp_pass:
        provider_str = "SMTP"
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = f"SweepSage Security <{smtp_user}>"
            msg["To"] = ", ".join(recipients)
            msg.attach(MIMEText(f"Your SweepSage reset code is: {code}", "plain", "utf-8"))
            msg.attach(MIMEText(html_content, "html", "utf-8"))
            with smtplib.SMTP(os.environ.get("SMTP_HOST", "smtp.gmail.com"), int(os.environ.get("SMTP_PORT", "587")), timeout=12) as s:
                s.ehlo()
                s.starttls()
                s.login(smtp_user, smtp_pass)
                s.sendmail(smtp_user, recipients, msg.as_string())
            status_str = "SENT"
        except Exception as e:
            status_str = "FAILED"
            err_str = str(e)
    else:
        status_str = "LOGGED_PENDING_CREDENTIALS"
        err_str = "No SMTP_PASSWORD configured in .env."
        print(f"[Password Reset] Code for {email}: {code} (valid 15 mins)")

    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO email_notifications (reference, recipient, subject, status, error, provider, html_body, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """, (f"RST-{email}", ", ".join(recipients), subject, status_str, err_str, provider_str, html_content, datetime.utcnow().isoformat()))
        conn.commit()
        conn.close()
    except Exception:
        pass

    return JSONResponse({
        "success": True,
        "email_status": status_str,
        "message": "6-digit reset code sent to sweepsage27@gmail.com and your email."
    })


@app.post("/api/admin/reset-password")
async def admin_reset_password(request: Request):
    """Verify 6-digit reset code with rate limiting, enforce password policy, and revoke old sessions."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    code = (data.get("code") or "").strip()
    new_password = data.get("new_password") or ""

    if not email or not code or not new_password:
        raise HTTPException(status_code=400, detail="Email, reset code, and new password are required.")
    pw_err = validate_password_strength(new_password)
    if pw_err:
        raise HTTPException(status_code=400, detail=pw_err)

    rate_key = f"reset:{get_client_ip(request)}:{email}"
    check_auth_rate_limit(rate_key)

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, reset_token, reset_expires_at FROM admin_users WHERE email = ?;", (email,))
    user = cur.fetchone()
    if not user or not user["reset_token"] or not hmac.compare_digest(code, str(user["reset_token"])):
        conn.close()
        record_auth_failure(rate_key)
        raise HTTPException(status_code=400, detail="Invalid reset code.")

    try:
        if datetime.utcnow() > datetime.fromisoformat(user["reset_expires_at"]):
            conn.close()
            raise HTTPException(status_code=400, detail="Reset code has expired. Please request a new one.")
    except HTTPException:
        raise
    except Exception:
        conn.close()
        raise HTTPException(status_code=400, detail="Invalid reset expiry.")

    clear_auth_failures(rate_key)
    pw_hash, salt = hash_password(new_password)
    cur.execute(
        "UPDATE admin_users SET password_hash = ?, salt = ?, reset_token = NULL, reset_expires_at = NULL WHERE id = ?;",
        (pw_hash, salt, user["id"])
    )
    # Invalidate all existing sessions for this user after password reset
    cur.execute("DELETE FROM admin_sessions WHERE LOWER(email) = ?;", (email,))
    conn.commit()
    conn.close()
    return JSONResponse({"success": True, "message": "Password updated successfully! You can now Sign In."})


@app.post("/api/admin/register", status_code=status.HTTP_201_CREATED)
async def admin_register(request: Request):
    """Create a pending admin ID (active=0) with name, email, phone, password for Admin Panel approval."""
    data = await request.json()
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    phone = (data.get("phone") or "").strip()
    password = data.get("password") or ""
    role = (data.get("role") or "Admin").strip() or "Admin"

    if not name or not email or not password:
        raise HTTPException(status_code=400, detail="Name, email, and password are required.")
    if not validate_email_format(email):
        raise HTTPException(status_code=400, detail="Please enter a valid Gmail / email address.")
    pw_err = validate_password_strength(password)
    if pw_err:
        raise HTTPException(status_code=400, detail=pw_err)

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, active FROM admin_users WHERE email = ?;", (email,))
    existing = cur.fetchone()
    if existing:
        conn.close()
        if not existing["active"]:
            raise HTTPException(status_code=409, detail="Request already submitted. Waiting for Admin Panel approval.")
        raise HTTPException(status_code=409, detail="An admin account with this email already exists.")

    pw_hash, salt = hash_password(password)
    approval_token = secrets.token_urlsafe(32)
    cur.execute(
        "INSERT INTO admin_users (email, name, phone, role, password_hash, salt, active, approval_token) VALUES (?, ?, ?, ?, ?, ?, 0, ?);",
        (email, name, phone, role, pw_hash, salt, approval_token)
    )
    conn.commit()
    conn.close()

    base_url = str(request.base_url).rstrip("/")
    email_res = send_admin_approval_email(name, email, role, approval_token, base_url)

    return JSONResponse({
        "success": True,
        "pending_approval": True,
        "email": email,
        "email_status": email_res.get("status"),
        "message": "Request submitted! An admin will review and approve your access in the Admin Panel."
    }, status_code=201)


@app.get("/api/admin/approve", response_class=HTMLResponse)
def approve_admin_by_email(token: str):
    """Approve a pending admin request when sweepsage27@gmail.com clicks Accept in email."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, email, name, role, active FROM admin_users WHERE approval_token = ?;", (token,))
    user = cur.fetchone()
    if not user:
        conn.close()
        return HTMLResponse(
            "<div style='font-family:sans-serif;max-width:520px;margin:60px auto;padding:30px;border:1px solid #e2e8f0;border-radius:16px;text-align:center;'>"
            "<h2 style='color:#ef4444;'>Link Expired or Already Used</h2>"
            "<p style='color:#64748b;'>This approval link is invalid or has already been processed.</p>"
            "</div>",
            status_code=404
        )

    cur.execute(
        "UPDATE admin_users SET active = 1, approved_by = 'sweepsage27@gmail.com', approval_token = NULL WHERE id = ?;",
        (user["id"],)
    )
    cur.execute("INSERT OR IGNORE INTO crm_coordinators (email, role) VALUES (?, ?);", (user["email"], user["role"]))
    conn.commit()
    conn.close()

    return HTMLResponse(
        f"<div style='font-family:sans-serif;max-width:520px;margin:60px auto;padding:32px;border:1px solid #d1fae5;background:#ecfdf5;border-radius:16px;text-align:center;'>"
        f"<h2 style='color:#059669;margin-top:0;'>✅ Admin Access Approved!</h2>"
        f"<p style='color:#065f46;font-size:15px;'><strong>{user['name']}</strong> ({user['email']}) can now log in to the SweepSage Admin Dashboard.</p>"
        f"<a href='/admin.html' style='display:inline-block;margin-top:16px;padding:10px 22px;background:#0f172a;color:#fff;text-decoration:none;border-radius:9999px;font-weight:700;'>Open Admin Dashboard</a>"
        f"</div>"
    )


@app.get("/api/admin/reject", response_class=HTMLResponse)
def reject_admin_by_email(token: str):
    """Reject and delete a pending admin request from email."""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, email, name FROM admin_users WHERE approval_token = ?;", (token,))
    user = cur.fetchone()
    if not user:
        conn.close()
        return HTMLResponse("<h3 style='font-family:sans-serif;text-align:center;margin-top:60px;'>Request not found or already processed.</h3>", status_code=404)

    cur.execute("DELETE FROM admin_users WHERE id = ?;", (user["id"],))
    conn.commit()
    conn.close()

    return HTMLResponse(
        f"<div style='font-family:sans-serif;max-width:520px;margin:60px auto;padding:32px;border:1px solid #fee2e2;background:#fef2f2;border-radius:16px;text-align:center;'>"
        f"<h2 style='color:#dc2626;margin-top:0;'>❌ Request Rejected</h2>"
        f"<p style='color:#7f1d1d;'>Access request for <strong>{user['name']}</strong> ({user['email']}) has been declined and removed.</p>"
        f"</div>"
    )


@app.post("/api/admin/users/{user_id}/approve")
def approve_admin_user_in_dashboard(user_id: int, request: Request):
    """Allow an already-logged-in admin to approve a pending request inside the dashboard."""
    admin = require_admin(request)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, email, role FROM admin_users WHERE id = ?;", (user_id,))
    user = cur.fetchone()
    if not user:
        conn.close()
        raise HTTPException(status_code=404, detail="Admin user not found")

    cur.execute(
        "UPDATE admin_users SET active = 1, approved_by = ?, approval_token = NULL WHERE id = ?;",
        (admin["email"], user_id)
    )
    cur.execute("INSERT OR IGNORE INTO crm_coordinators (email, role) VALUES (?, ?);", (user["email"], user["role"]))
    conn.commit()
    conn.close()
    return JSONResponse({"success": True, "id": user_id, "email": user["email"]})


@app.get("/api/admin/users")
def list_admin_users(request: Request):
    """List all registered & pending admin accounts (without password hashes)."""
    require_admin(request)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, email, name, phone, role, active, approved_by, created_at FROM admin_users ORDER BY active ASC, id DESC;")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return JSONResponse({"success": True, "users": rows})


@app.delete("/api/admin/users/{user_id}")
def delete_admin_user(user_id: int, request: Request):
    """Delete an admin account (prevents deleting the currently logged-in admin)."""
    admin = require_admin(request)
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT email FROM admin_users WHERE id = ?;", (user_id,))
    row = cur.fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Admin user not found")
    if row["email"].lower() == admin["email"].lower():
        conn.close()
        raise HTTPException(status_code=400, detail="You cannot delete your own active admin account.")
    cur.execute("DELETE FROM admin_users WHERE id = ?;", (user_id,))
    conn.commit()
    conn.close()
    return JSONResponse({"success": True, "id": user_id})


@app.post("/api/admin/logout")
def admin_logout(request: Request):
    """Invalidate current admin session."""
    admin = get_current_admin(request)
    if admin:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM admin_sessions WHERE token = ?;", (admin["token_hash"],))
        conn.commit()
        conn.close()

    resp = JSONResponse({"success": True, "message": "Logged out successfully"})
    resp.delete_cookie("ss_admin_session", path="/")
    return resp


@app.get("/api/admin/me")
def admin_me(request: Request):
    """Check whether the caller has a valid admin session."""
    admin = get_current_admin(request)
    if not admin:
        return JSONResponse({"authenticated": False}, status_code=401)
    return JSONResponse({
        "authenticated": True,
        "email": admin["email"],
        "name": admin["name"],
        "role": admin["role"]
    })


@app.get("/api/admin/stats")
def get_admin_stats(request: Request):
    """Return real-time aggregated KPI metrics directly from SQLite."""
    require_admin(request)
    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute("SELECT status, price, service FROM bookings;")
    bookings = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT status FROM creators WHERE active = 1;")
    creators = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT COUNT(*) FROM vip_members;")
    vip_count = cur.fetchone()[0]

    cur.execute("SELECT amount, status FROM payouts;")
    payouts = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT COUNT(*) FROM crm_invoices;")
    crm_count = cur.fetchone()[0]
    conn.close()

    active_statuses = {"CONFIRMED", "ON_WAY", "IN_PROGRESS", "PENDING"}
    active_bookings = sum(1 for b in bookings if (b.get("status") or "").upper() in active_statuses)
    completed_bookings = sum(1 for b in bookings if (b.get("status") or "").upper() == "COMPLETED")
    total_revenue = 0
    for b in bookings:
        digits = "".join(ch for ch in str(b.get("price") or "0") if ch.isdigit())
        total_revenue += int(digits) if digits else 0

    standby_creators = sum(1 for c in creators if "standby" in (c.get("status") or "").lower() or "ready" in (c.get("status") or "").lower())
    busy_creators = len(creators) - standby_creators

    pending_payouts = sum(float(p.get("amount") or 0) for p in payouts if p.get("status") != "Settled & Paid")
    disbursed_payouts = sum(float(p.get("amount") or 0) for p in payouts if p.get("status") == "Settled & Paid")

    return JSONResponse({
        "success": True,
        "stats": {
            "total_bookings": len(bookings),
            "active_bookings": active_bookings,
            "completed_bookings": completed_bookings,
            "total_revenue": total_revenue,
            "total_creators": len(creators),
            "standby_creators": standby_creators,
            "busy_creators": busy_creators,
            "vip_count": vip_count,
            "pending_payouts": pending_payouts,
            "disbursed_payouts": disbursed_payouts,
            "crm_proposals": crm_count
        }
    })


# -------------------------------------------------------------
# STATIC FILE SERVING FOR FRONTEND PAGES & ASSETS
# -------------------------------------------------------------
if BASE_DIR.exists():
    app.mount("/", StaticFiles(directory=str(BASE_DIR), html=True), name="static")


# -------------------------------------------------------------
# MAIN APP ENTRY FOR DIRECT EXECUTION
# -------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn
    print("Starting SweepSage FastAPI Server on http://127.0.0.1:8000 ...")
    uvicorn.run("backend.app:app", host="127.0.0.1", port=8000, reload=True)
