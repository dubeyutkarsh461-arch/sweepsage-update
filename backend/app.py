"""
SweepSage Unified Backend & Database Engine
FastAPI REST API with SQLite persistent storage.
Compatible with Vercel Serverless, Local Python, and production deployments.
"""
from fastapi import FastAPI, HTTPException, Request, Depends, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import sqlite3
import json
import os
import shutil
import random
import string
from datetime import datetime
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

        # Run schema migrations for any existing tables
        run_migrations(conn)

        # Seed founder email if empty
        cur.execute("INSERT OR IGNORE INTO crm_coordinators (email, role) VALUES ('dubeyutkarsh461@gmail.com', 'Founder');")

        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Database init notice: {e}")


# Initialize database schema and tables
init_db()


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
def delete_booking(reference: str):
    """Delete a booking from the database (Admin only)."""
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
def clear_all_bookings():
    """Wipe all bookings from SQLite database (Operations / Admin Reset)."""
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
# ADMIN AUTHENTICATION
# -------------------------------------------------------------

@app.post("/api/admin/login")
async def admin_login(request: Request):
    """Admin login endpoint."""
    data = await request.json()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    # Founder/lead credentials check
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT email, role FROM crm_coordinators WHERE email = ?;", (email,))
    coord = cur.fetchone()
    conn.close()

    # Allow authorized coordinator or master pass
    if coord or email in ["dubeyutkarsh461@gmail.com", "admin@sweepsage.com"]:
        return JSONResponse({
            "success": True,
            "token": "ss_auth_admin_" + ''.join(random.choices(string.ascii_letters + string.digits, k=32)),
            "email": email,
            "role": coord["role"] if coord else "Admin",
            "message": "Authenticated successfully"
        })

    raise HTTPException(status_code=401, detail="Unauthorized: invalid email or access not granted")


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
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
