# ============================================================
# 📊 ROE Exam Dashboard — Streamlit Cloud Version
# ------------------------------------------------------------
# This version uses Streamlit Secrets instead of local .env
# for loading Google Drive credentials and file paths.
# Safe for deployment on Streamlit Cloud.
# ============================================================

import streamlit as st
from pydrive2.auth import GoogleAuth
from pydrive2.drive import GoogleDrive
from oauth2client.service_account import ServiceAccountCredentials
from streamlit_autorefresh import st_autorefresh
from datetime import datetime, timezone, timedelta
import tempfile
import json
import os
from collections.abc import Mapping

# ------------------------------------------------------------
# 🧩 STEP 1: Load secrets from Streamlit Cloud
# ------------------------------------------------------------
try:
    GOOGLE_JSON = st.secrets["google_service_account_json"]
    FOLDER_ID = st.secrets["folder_id"]
    FILES_INFO = {
        "Q1_Ans": st.secrets["filepaths"]["q1_ans"],
        "Q2_Ans": st.secrets["filepaths"]["q2_ans"],
        "Q3_Ans": st.secrets["filepaths"]["q3_ans"],
        "Q4_Ans": st.secrets["filepaths"]["q4_ans"],
        "Q5_Ans": st.secrets["filepaths"]["q5_ans"],
        "Q6_Ans": st.secrets["filepaths"]["q6_ans"],
        "Q7_Ans": st.secrets["filepaths"]["q7_ans"],
        "Q8_Ans": st.secrets["filepaths"]["q8_ans"],
        "Q9_Ans": st.secrets["filepaths"]["q9_ans"],
        "Q10_Ans": st.secrets["filepaths"]["q10_ans"]
    }
except Exception as e:
    st.error("❌ Missing or invalid Streamlit secrets configuration.")
    st.stop()

# ------------------------------------------------------------
# 🛠️ Helper: Convert AttrDict to plain dict recursively
# ------------------------------------------------------------
def attrdict_to_dict(obj):
    if isinstance(obj, Mapping):
        return {k: attrdict_to_dict(v) for k, v in obj.items()}
    else:
        return obj

GOOGLE_JSON_DICT = attrdict_to_dict(GOOGLE_JSON)

# ------------------------------------------------------------
# 🧾 STEP 2: Write the Google Service Account JSON temporarily
# ------------------------------------------------------------
# Streamlit secrets cannot store actual files, only strings.
# So, we write the JSON content into a temporary file for Google API.
# ------------------------------------------------------------
with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as tmpfile:
    tmpfile.write(json.dumps(GOOGLE_JSON_DICT).encode("utf-8"))
    GOOGLE_JSON_PATH = tmpfile.name

# ------------------------------------------------------------
# ⚙️ STEP 3: Google Drive API Setup
# ------------------------------------------------------------
scope = ['https://www.googleapis.com/auth/drive']

# Validate the existence of temp JSON and folder ID
if not GOOGLE_JSON_PATH or not os.path.exists(GOOGLE_JSON_PATH):
    st.error("❌ Google service account JSON file not found or path invalid.")
    st.stop()

if not FOLDER_ID:
    st.error("❌ FOLDER_ID not found in Streamlit secrets.")
    st.stop()

# ------------------------------------------------------------
# 🔐 STEP 4: Authenticate with Google Drive
# ------------------------------------------------------------
try:
    credentials = ServiceAccountCredentials.from_json_keyfile_name(
        GOOGLE_JSON_PATH, scopes=scope
    )
    gauth = GoogleAuth()
    gauth.credentials = credentials
    drive = GoogleDrive(gauth)
except Exception as e:
    st.error(f"⚠️ Google Drive authentication failed: {str(e)}")
    st.stop()

# ------------------------------------------------------------
# 🧠 STEP 5: Helper Functions
# ------------------------------------------------------------
def get_file_metadata(file_id):
    """Fetch file size and modified timestamp from Google Drive."""
    try:
        file = drive.CreateFile({'id': file_id})
        file.FetchMetadata(fields="title, fileSize, modifiedDate")
        size = int(file.get('fileSize', 0))
        modified_str = file.get('modifiedDate', None)
        modified_dt = (
            datetime.strptime(modified_str, "%Y-%m-%dT%H:%M:%S.%fZ").replace(tzinfo=timezone.utc)
            if modified_str else None
        )
        return size, modified_dt
    except Exception as e:
        return None, None, str(e)

def get_status(size, modified_dt):
    """Determine file status based on size and last modified time."""
    if size is None or modified_dt is None:
        return "error"

    now = datetime.now(timezone.utc)
    if size <= 1024:
        return "red"  # Empty or small file — likely new or not uploaded properly
    elif now - modified_dt < timedelta(minutes=10):
        return "orange"  # Recently updated (active work)
    else:
        return "green"  # Stable (no recent updates)

def status_color_map(status):
    """Map statuses to color codes for display."""
    return {
        "red": "#ff0000",
        "orange": "#ff7f00",
        "green": "#28a745",
        "error": "#dc3545"
    }.get(status, "#6c757d")  # Default gray

# ------------------------------------------------------------
# 🖥️ STEP 6: Main Streamlit Dashboard
# ------------------------------------------------------------
def main():
    st.set_page_config(page_title="ROE Exam Dashboard")
    st.title("📊 ROE Exam Dashboard")
    st.caption("Monitoring live status of question documents in Google Drive")

    # Auto-refresh every 30 seconds
    st_autorefresh(interval=30 * 1000, limit=None, key="datarefresh")

    # Layout: 5 boxes per row
    keys = list(FILES_INFO.keys())
    cols_per_row = 5

    for row_start in range(0, len(keys), cols_per_row):
        cols = st.columns(cols_per_row)
        for i, key in enumerate(keys[row_start:row_start + cols_per_row]):
            file_id = FILES_INFO[key]
            size, modified_dt, error_msg = None, None, None

            try:
                result = get_file_metadata(file_id)
                if len(result) == 3:
                    size, modified_dt, error_msg = result
                else:
                    size, modified_dt = result

                if size is None or modified_dt is None:
                    status = "error"
                    if not error_msg:
                        error_msg = f"Could not fetch metadata for {key}"
                else:
                    status = get_status(size, modified_dt)

            except Exception as e:
                error_msg = f"Error fetching file {key}: {str(e)}"
                status = "error"

            color = status_color_map(status)

            with cols[i]:
                st.markdown(
                    f"""
                    <div style='
                        background-color: {color};
                        color: white;
                        padding: 20px;
                        text-align: center;
                        border-radius: 10px;
                        font-weight: bold;
                        font-size: 16px;
                        margin-bottom: 10px;
                    '>{key}</div>
                    """,
                    unsafe_allow_html=True
                )

                if modified_dt:
                    local_time = modified_dt.astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
                    st.caption(f"🕒 Last updated: {local_time}")

                if error_msg:
                    st.error(error_msg)

        st.markdown("<br>", unsafe_allow_html=True)

# ------------------------------------------------------------
# 🚀 STEP 7: Run the app
# ------------------------------------------------------------
if __name__ == "__main__":
    main()
