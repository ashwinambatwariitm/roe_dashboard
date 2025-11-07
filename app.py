import streamlit as st
from pydrive2.auth import GoogleAuth
from pydrive2.drive import GoogleDrive
from oauth2client.service_account import ServiceAccountCredentials
from streamlit_autorefresh import st_autorefresh
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
import os

# --- Load environment variables from .env file ---
load_dotenv()

# --- Google Drive API Setup ---
scope = ['https://www.googleapis.com/auth/drive']

GOOGLE_JSON_PATH = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
FOLDER_ID = os.getenv("FOLDER_ID")
FILE_Q1_PATH=os.getenv("FILEPATH_Q1_ANS")
FILE_Q2_PATH=os.getenv("FILEPATH_Q2_ANS")
FILE_Q3_PATH=os.getenv("FILEPATH_Q3_ANS")
FILE_Q4_PATH=os.getenv("FILEPATH_Q4_ANS")
FILE_Q5_PATH=os.getenv("FILEPATH_Q5_ANS")
FILE_Q6_PATH=os.getenv("FILEPATH_Q6_ANS")
FILE_Q7_PATH=os.getenv("FILEPATH_Q7_ANS")
FILE_Q8_PATH=os.getenv("FILEPATH_Q8_ANS")
FILE_Q9_PATH=os.getenv("FILEPATH_Q9_ANS")
FILE_Q10_PATH=os.getenv("FILEPATH_Q10_ANS")

# --- Validate environment variables ---
if not GOOGLE_JSON_PATH or not os.path.exists(GOOGLE_JSON_PATH):
    st.error("❌ Google service account JSON file not found or path invalid.")
    st.stop()

if not FOLDER_ID:
    st.error("❌ FOLDER_ID not found in environment variables.")
    st.stop()

# --- Authenticate with Google Drive ---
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

# --- File IDs mapping ---
FILES_INFO = {
    "Q1_Ans": FILE_Q1_PATH,
    "Q2_Ans": FILE_Q2_PATH,
    "Q3_Ans": FILE_Q3_PATH,
    "Q4_Ans": FILE_Q4_PATH,
    "Q5_Ans": FILE_Q5_PATH,
    "Q6_Ans": FILE_Q6_PATH,
    "Q7_Ans": FILE_Q7_PATH,
    "Q8_Ans": FILE_Q8_PATH,
    "Q9_Ans": FILE_Q9_PATH,
    "Q10_Ans":FILE_Q10_PATH
}

# --- Helper functions ---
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
        return "red"  # empty or new
    elif now - modified_dt < timedelta(minutes=10):
        return "orange"  # recently updated
    else:
        return "green"  # stable


def status_color_map(status):
    """Map statuses to color codes."""
    return {
        "red": "#ff0000",
        "orange": "#ff7f00",
        "green": "#28a745",
        "error": "#dc3545"
    }.get(status, "#6c757d")  # default gray


# --- Main Dashboard ---
def main():
    st.set_page_config(page_title="ROE Exam Dashboard")
    st.title("📊 ROE Exam Dashboard")
    st.caption("Monitoring live status of question documents in Google Drive")

    # Auto-refresh every 30 seconds
    st_autorefresh(interval=30 * 1000, limit=None, key="datarefresh")

    # Prepare layout with 5 boxes per row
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

        # Add spacing between rows
        st.markdown("<br>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
