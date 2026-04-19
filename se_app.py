"""
Smart Traffic Violation Detection System — Streamlit Web App
Author: Sanjit Singh | Roll No: 24BECCS45
Course: Software Engineering (BECCS2C025)
Central University of Jammu
"""

import streamlit as st
import sqlite3
import hashlib
import datetime
import pandas as pd
import io
import os

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Traffic Violation System",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* Hide default streamlit elements */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1.5rem; padding-bottom: 2rem; }

/* Top header bar */
.top-bar {
    background: #0A0A0A;
    color: #fff;
    padding: 14px 28px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 1.5rem;
}
.top-bar h1 {
    font-family: 'Syne', sans-serif;
    font-size: 20px;
    font-weight: 800;
    letter-spacing: -0.5px;
    margin: 0;
    color: #fff;
}
.top-bar .badge {
    background: #FF4444;
    color: #fff;
    font-size: 11px;
    font-weight: 600;
    padding: 4px 10px;
    border-radius: 20px;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

/* Metric cards */
.metric-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 1.5rem; }
.metric-card {
    background: #fff;
    border: 1px solid #EBEBEB;
    border-radius: 12px;
    padding: 18px 20px;
}
.metric-label { font-size: 12px; color: #888; font-weight: 500; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 6px; }
.metric-value { font-family: 'Syne', sans-serif; font-size: 32px; font-weight: 800; color: #0A0A0A; line-height: 1; }
.metric-sub { font-size: 12px; color: #aaa; margin-top: 4px; }

/* Alert banners */
.alert-danger {
    background: #FFF0F0;
    border-left: 4px solid #FF4444;
    border-radius: 0 8px 8px 0;
    padding: 12px 16px;
    margin: 10px 0;
    font-size: 14px;
    color: #CC0000;
    font-weight: 500;
}
.alert-success {
    background: #F0FFF4;
    border-left: 4px solid #22C55E;
    border-radius: 0 8px 8px 0;
    padding: 12px 16px;
    margin: 10px 0;
    font-size: 14px;
    color: #166534;
    font-weight: 500;
}
.alert-info {
    background: #F0F7FF;
    border-left: 4px solid #3B82F6;
    border-radius: 0 8px 8px 0;
    padding: 12px 16px;
    margin: 10px 0;
    font-size: 14px;
    color: #1D4ED8;
    font-weight: 500;
}

/* Section heading */
.section-heading {
    font-family: 'Syne', sans-serif;
    font-size: 17px;
    font-weight: 700;
    color: #0A0A0A;
    margin: 1.5rem 0 0.75rem;
    padding-bottom: 8px;
    border-bottom: 2px solid #0A0A0A;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* Login page */
.login-wrapper {
    max-width: 420px;
    margin: 60px auto;
    background: #fff;
    border: 1px solid #EBEBEB;
    border-radius: 16px;
    padding: 40px 36px;
    box-shadow: 0 4px 40px rgba(0,0,0,0.06);
}
.login-title {
    font-family: 'Syne', sans-serif;
    font-size: 26px;
    font-weight: 800;
    color: #0A0A0A;
    text-align: center;
    margin-bottom: 4px;
}
.login-sub {
    font-size: 13px;
    color: #888;
    text-align: center;
    margin-bottom: 28px;
}

/* Violation tag */
.vtag {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 600;
}
.vtag-over { background: #FFF0F0; color: #CC0000; }
.vtag-signal { background: #FFF7ED; color: #C2410C; }
.vtag-none { background: #F0FFF4; color: #166534; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #0A0A0A !important;
}
section[data-testid="stSidebar"] * {
    color: #fff !important;
}
section[data-testid="stSidebar"] .stRadio label {
    color: #ccc !important;
    font-size: 14px;
}
section[data-testid="stSidebar"] hr {
    border-color: #333 !important;
}
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# DATABASE FUNCTIONS
# ─────────────────────────────────────────────
DB_PATH = "traffic_violations.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'officer'
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS violations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vehicle_number TEXT NOT NULL,
        violation_type TEXT NOT NULL,
        speed REAL,
        signal_status TEXT,
        timestamp TEXT NOT NULL,
        location TEXT,
        officer TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        action TEXT NOT NULL,
        user TEXT,
        timestamp TEXT NOT NULL
    )""")
    hashed = hashlib.sha256("admin123".encode()).hexdigest()
    c.execute("INSERT OR IGNORE INTO users (username, password, role) VALUES (?,?,?)",
              ("admin", hashed, "admin"))
    conn.commit()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def authenticate(username, password):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, username, role FROM users WHERE username=? AND password=?",
              (username, hash_password(password)))
    row = c.fetchone()
    conn.close()
    if row:
        log_action(f"Login: {username}", username)
        return {"id": row[0], "username": row[1], "role": row[2]}
    log_action(f"Failed login attempt: {username}", "SYSTEM")
    return None

def log_action(action, user="SYSTEM"):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO logs (action, user, timestamp) VALUES (?,?,?)", (action, user, ts))
    conn.commit()
    conn.close()

def store_violation(vehicle_number, violation_type, speed, signal_status, location, officer):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("""INSERT INTO violations
        (vehicle_number, violation_type, speed, signal_status, timestamp, location, officer)
        VALUES (?,?,?,?,?,?,?)""",
        (vehicle_number, violation_type, speed, signal_status, ts, location, officer))
    conn.commit()
    conn.close()
    log_action(f"Violation: {violation_type} — {vehicle_number}", officer)

def detect_violations(vehicle_number, speed, signal_status, vehicle_moving, location, officer):
    SPEED_LIMIT = 60
    found = []
    if speed > SPEED_LIMIT:
        found.append("Overspeeding")
        store_violation(vehicle_number, "Overspeeding", speed, signal_status, location, officer)
    if signal_status.upper() == "RED" and vehicle_moving:
        found.append("Signal Violation")
        store_violation(vehicle_number, "Signal Violation", speed, signal_status, location, officer)
    return found

def get_all_violations():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM violations ORDER BY timestamp DESC", conn)
    conn.close()
    return df

def get_logs():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM logs ORDER BY timestamp DESC LIMIT 100", conn)
    conn.close()
    return df

def get_stats():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM violations")
    total = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM violations WHERE violation_type='Overspeeding'")
    over = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM violations WHERE violation_type='Signal Violation'")
    signal = c.fetchone()[0]
    c.execute("SELECT COUNT(DISTINCT vehicle_number) FROM violations")
    vehicles = c.fetchone()[0]
    conn.close()
    return total, over, signal, vehicles

def register_user(username, password, role):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (username, password, role) VALUES (?,?,?)",
                  (username, hash_password(password), role))
        conn.commit()
        conn.close()
        log_action(f"New user registered: {username} ({role})", "admin")
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False


# ─────────────────────────────────────────────
# INITIALIZE
# ─────────────────────────────────────────────
init_db()

# Session state
if "user" not in st.session_state:
    st.session_state.user = None
if "page" not in st.session_state:
    st.session_state.page = "Dashboard"


# ─────────────────────────────────────────────
# LOGIN PAGE
# ─────────────────────────────────────────────
def show_login():
    st.markdown("""
    <div style="text-align:center; margin-top: 30px;">
        <div style="font-size:48px;">🚦</div>
    </div>
    <div class="login-wrapper">
        <div class="login-title">Traffic Violation System</div>
        <div class="login-sub">Central University of Jammu — CSE Cyber Security</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
        with st.container():
            st.markdown("#### Sign in to your account")
            username = st.text_input("Username", placeholder="Enter username")
            password = st.text_input("Password", type="password", placeholder="Enter password")
            st.markdown("<div style='height:4px'></div>", unsafe_allow_html=True)

            if st.button("🔐  Login", use_container_width=True, type="primary"):
                if username and password:
                    user = authenticate(username, password)
                    if user:
                        st.session_state.user = user
                        st.rerun()
                    else:
                        st.markdown('<div class="alert-danger">❌ Invalid username or password</div>',
                                    unsafe_allow_html=True)
                else:
                    st.markdown('<div class="alert-info">ℹ️ Please enter both username and password</div>',
                                unsafe_allow_html=True)

            st.markdown("""
            <div style="margin-top:20px; padding:12px; background:#F8F8F8;
                        border-radius:8px; font-size:12px; color:#666; text-align:center;">
                Default credentials<br>
                <strong style="color:#0A0A0A">Username:</strong> admin &nbsp;|&nbsp;
                <strong style="color:#0A0A0A">Password:</strong> admin123
            </div>
            """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
def show_header():
    user = st.session_state.user
    role_badge = "ADMIN" if user["role"] == "admin" else "OFFICER"
    badge_color = "#FF4444" if user["role"] == "admin" else "#3B82F6"
    st.markdown(f"""
    <div class="top-bar">
        <h1>🚦 Smart Traffic Violation Detection System</h1>
        <div style="display:flex;align-items:center;gap:12px;">
            <span style="font-size:13px;color:#aaa;">👤 {user['username']}</span>
            <span class="badge" style="background:{badge_color}">{role_badge}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
def show_sidebar():
    user = st.session_state.user
    with st.sidebar:
        st.markdown("""
        <div style="padding:16px 0 8px;">
            <div style="font-family:'Syne',sans-serif;font-size:18px;font-weight:800;
                        color:#fff;letter-spacing:-0.3px;">Navigation</div>
        </div>
        """, unsafe_allow_html=True)

        pages = ["📊 Dashboard", "🚗 Detect Violation", "📋 All Violations", "📄 Reports"]
        if user["role"] == "admin":
            pages += ["📜 System Logs", "👥 Manage Users"]

        for p in pages:
            label = p.split(" ", 1)[1]
            if st.button(p, use_container_width=True,
                         type="primary" if st.session_state.page == label else "secondary"):
                st.session_state.page = label
                st.rerun()

        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.user = None
            st.session_state.page = "Dashboard"
            st.rerun()


# ─────────────────────────────────────────────
# PAGE: DASHBOARD
# ─────────────────────────────────────────────
def page_dashboard():
    total, over, signal, vehicles = get_stats()

    st.markdown("""<div class="section-heading">📊 Dashboard Overview</div>""",
                unsafe_allow_html=True)

    # Metric cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Violations</div>
            <div class="metric-value">{total}</div>
            <div class="metric-sub">All time</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Overspeeding</div>
            <div class="metric-value" style="color:#FF4444">{over}</div>
            <div class="metric-sub">Speed &gt; 60 km/h</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Signal Violations</div>
            <div class="metric-value" style="color:#F97316">{signal}</div>
            <div class="metric-sub">Red light jumped</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Unique Vehicles</div>
            <div class="metric-value" style="color:#3B82F6">{vehicles}</div>
            <div class="metric-sub">Distinct plates</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # Charts
    df = get_all_violations()
    if not df.empty:
        col_left, col_right = st.columns(2)

        with col_left:
            st.markdown("<div class='section-heading'>Violation Breakdown</div>",
                        unsafe_allow_html=True)
            chart_data = df["violation_type"].value_counts().reset_index()
            chart_data.columns = ["Violation Type", "Count"]
            st.bar_chart(chart_data.set_index("Violation Type"), color="#FF4444")

        with col_right:
            st.markdown("<div class='section-heading'>Recent Violations</div>",
                        unsafe_allow_html=True)
            recent = df.head(8)[["vehicle_number", "violation_type", "speed", "timestamp"]]
            recent.columns = ["Vehicle", "Type", "Speed (km/h)", "Time"]
            st.dataframe(recent, use_container_width=True, hide_index=True)
    else:
        st.markdown('<div class="alert-info">ℹ️ No violations recorded yet. Use Detect Violation to add records.</div>',
                    unsafe_allow_html=True)


# ─────────────────────────────────────────────
# PAGE: DETECT VIOLATION
# ─────────────────────────────────────────────
def page_detect():
    st.markdown("<div class='section-heading'>🚗 Enter Vehicle Data & Detect Violations</div>",
                unsafe_allow_html=True)

    with st.form("violation_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            vehicle_number = st.text_input("🚘 Vehicle Number",
                                           placeholder="e.g. MH01AB1234").upper()
            speed = st.number_input("⚡ Vehicle Speed (km/h)",
                                    min_value=0.0, max_value=300.0,
                                    value=0.0, step=1.0)
            location = st.text_input("📍 Location",
                                     placeholder="e.g. Highway 1, Sector 7")

        with col2:
            signal_status = st.selectbox("🚦 Signal Status",
                                         ["GREEN", "RED", "YELLOW"])
            vehicle_moving = st.radio("🚙 Is Vehicle Moving?",
                                      ["Yes", "No"], horizontal=True)
            st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
            st.markdown(f"""
            <div style="background:#F8F8F8; border-radius:8px; padding:12px; font-size:13px; color:#555;">
                <strong>Speed Limit:</strong> 60 km/h<br>
                <strong>Current Input:</strong> {speed} km/h
                {"&nbsp; 🔴 OVER LIMIT" if speed > 60 else "&nbsp; 🟢 Within limit"}
            </div>
            """, unsafe_allow_html=True)

        submitted = st.form_submit_button("🔍  Check for Violations",
                                          use_container_width=True, type="primary")

    if submitted:
        if not vehicle_number or not location:
            st.markdown('<div class="alert-info">⚠️ Please fill in Vehicle Number and Location.</div>',
                        unsafe_allow_html=True)
        else:
            is_moving = vehicle_moving == "Yes"
            officer = st.session_state.user["username"]
            violations = detect_violations(vehicle_number, speed, signal_status,
                                           is_moving, location, officer)

            st.markdown("---")
            st.markdown("### 📋 Detection Result")

            if violations:
                for v in violations:
                    icon = "🚨" if v == "Overspeeding" else "🛑"
                    st.markdown(f'<div class="alert-danger">{icon} <strong>{v}</strong> detected for vehicle <strong>{vehicle_number}</strong> — recorded successfully.</div>',
                                unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="alert-success">✅ No violations detected for <strong>{vehicle_number}</strong>. Vehicle is compliant.</div>',
                            unsafe_allow_html=True)

            # Show summary card
            st.markdown(f"""
            <div style="background:#F8F8F8; border-radius:10px; padding:16px 20px; margin-top:12px; font-size:13px; line-height:2;">
                <strong>Vehicle:</strong> {vehicle_number} &nbsp;|&nbsp;
                <strong>Speed:</strong> {speed} km/h &nbsp;|&nbsp;
                <strong>Signal:</strong> {signal_status}<br>
                <strong>Moving:</strong> {vehicle_moving} &nbsp;|&nbsp;
                <strong>Location:</strong> {location} &nbsp;|&nbsp;
                <strong>Officer:</strong> {officer}
            </div>
            """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# PAGE: ALL VIOLATIONS
# ─────────────────────────────────────────────
def page_violations():
    st.markdown("<div class='section-heading'>📋 All Violation Records</div>",
                unsafe_allow_html=True)

    df = get_all_violations()
    if df.empty:
        st.markdown('<div class="alert-info">ℹ️ No violation records found.</div>',
                    unsafe_allow_html=True)
        return

    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        search = st.text_input("🔍 Search by Vehicle Number", placeholder="e.g. MH01AB1234").upper()
    with col2:
        vtype = st.selectbox("Filter by Type", ["All", "Overspeeding", "Signal Violation"])
    with col3:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        st.markdown(f"<div style='font-size:13px;color:#888;margin-top:4px;'>Showing {len(df)} total records</div>",
                    unsafe_allow_html=True)

    # Apply filters
    if search:
        df = df[df["vehicle_number"].str.contains(search, case=False, na=False)]
    if vtype != "All":
        df = df[df["violation_type"] == vtype]

    if df.empty:
        st.markdown('<div class="alert-info">No records match the filter.</div>',
                    unsafe_allow_html=True)
    else:
        st.dataframe(
            df[["id", "vehicle_number", "violation_type", "speed",
                "signal_status", "timestamp", "location", "officer"]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "id": st.column_config.NumberColumn("ID", width="small"),
                "vehicle_number": st.column_config.TextColumn("Vehicle No.", width="medium"),
                "violation_type": st.column_config.TextColumn("Violation", width="medium"),
                "speed": st.column_config.NumberColumn("Speed (km/h)", format="%.1f km/h"),
                "signal_status": st.column_config.TextColumn("Signal"),
                "timestamp": st.column_config.TextColumn("Timestamp"),
                "location": st.column_config.TextColumn("Location"),
                "officer": st.column_config.TextColumn("Officer"),
            }
        )


# ─────────────────────────────────────────────
# PAGE: REPORTS
# ─────────────────────────────────────────────
def page_reports():
    st.markdown("<div class='section-heading'>📄 Generate Reports</div>",
                unsafe_allow_html=True)

    df = get_all_violations()
    total, over, signal, vehicles = get_stats()

    # Summary stats
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Violations", total)
    with col2:
        st.metric("Overspeeding Cases", over)
    with col3:
        st.metric("Signal Violations", signal)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    if df.empty:
        st.markdown('<div class="alert-info">ℹ️ No data available to export.</div>',
                    unsafe_allow_html=True)
        return

    # CSV Download
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    csv_data = csv_buffer.getvalue()

    col_a, col_b = st.columns(2)
    with col_a:
        st.download_button(
            label="⬇️  Download CSV Report",
            data=csv_data,
            file_name=f"violation_report_{datetime.date.today()}.csv",
            mime="text/csv",
            use_container_width=True,
            type="primary"
        )
    with col_b:
        # Excel download
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False, sheet_name="Violations")
        excel_data = excel_buffer.getvalue()
        st.download_button(
            label="⬇️  Download Excel Report",
            data=excel_data,
            file_name=f"violation_report_{datetime.date.today()}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )

    st.markdown("<div class='section-heading'>Preview</div>", unsafe_allow_html=True)
    st.dataframe(df.head(20), use_container_width=True, hide_index=True)
    log_action("Report page viewed", st.session_state.user["username"])


# ─────────────────────────────────────────────
# PAGE: SYSTEM LOGS (Admin only)
# ─────────────────────────────────────────────
def page_logs():
    st.markdown("<div class='section-heading'>📜 System Audit Logs</div>",
                unsafe_allow_html=True)
    st.markdown('<div class="alert-info">ℹ️ Showing last 100 system actions.</div>',
                unsafe_allow_html=True)

    df = get_logs()
    if df.empty:
        st.write("No logs yet.")
    else:
        st.dataframe(df[["timestamp", "user", "action"]],
                     use_container_width=True, hide_index=True)


# ─────────────────────────────────────────────
# PAGE: MANAGE USERS (Admin only)
# ─────────────────────────────────────────────
def page_users():
    st.markdown("<div class='section-heading'>👥 Manage Users</div>",
                unsafe_allow_html=True)

    with st.form("register_form"):
        st.markdown("#### Register New User")
        col1, col2, col3 = st.columns(3)
        with col1:
            new_user = st.text_input("Username")
        with col2:
            new_pass = st.text_input("Password", type="password")
        with col3:
            new_role = st.selectbox("Role", ["officer", "admin"])

        submitted = st.form_submit_button("➕ Register User", type="primary")

    if submitted:
        if new_user and new_pass:
            if register_user(new_user, new_pass, new_role):
                st.markdown(f'<div class="alert-success">✅ User <strong>{new_user}</strong> registered as {new_role}.</div>',
                            unsafe_allow_html=True)
            else:
                st.markdown('<div class="alert-danger">❌ Username already exists.</div>',
                            unsafe_allow_html=True)
        else:
            st.markdown('<div class="alert-info">⚠️ Please fill in all fields.</div>',
                        unsafe_allow_html=True)

    # Show existing users
    st.markdown("<div class='section-heading'>Existing Users</div>", unsafe_allow_html=True)
    conn = sqlite3.connect(DB_PATH)
    users_df = pd.read_sql_query("SELECT id, username, role FROM users", conn)
    conn.close()
    st.dataframe(users_df, use_container_width=True, hide_index=True)


# ─────────────────────────────────────────────
# MAIN ROUTER
# ─────────────────────────────────────────────
if st.session_state.user is None:
    show_login()
else:
    show_header()
    show_sidebar()

    page = st.session_state.page
    user = st.session_state.user

    if page == "Dashboard":
        page_dashboard()
    elif page == "Detect Violation":
        page_detect()
    elif page == "All Violations":
        page_violations()
    elif page == "Reports":
        page_reports()
    elif page == "System Logs":
        if user["role"] == "admin":
            page_logs()
        else:
            st.error("Access denied. Admin only.")
    elif page == "Manage Users":
        if user["role"] == "admin":
            page_users()
        else:
            st.error("Access denied. Admin only.")
