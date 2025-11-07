# ROE Exam Dashboard

This is a **Streamlit dashboard** to monitor the status of answer files for ROE exam questions stored in Google Drive. Each file corresponds to a question (Q1–Q10). The dashboard shows the **status of each file** using color-coded boxes.

---

## Features

- **Monitor individual files** in a shared Google Drive folder.
- **Color-coded status**:
  - **Red**: File is empty or newly created (≤1KB).
  - **Orange**: File is updated recently (<10 minutes) and size >1KB.
  - **Green**: File has content (>1KB) and has not been modified for ≥10 minutes.
- **Automatic refresh** every 30 seconds.
- Displays **10 boxes** for 10 question files, each with its status.
- Supports Google Docs and text files.

---

## Folder Structure in Google Drive

```bash
ROE_Exam (Google Drive folder)
├── Q1_Ans
├── Q2_Ans
├── Q3_Ans
├── Q4_Ans
├── Q5_Ans
├── Q6_Ans
├── Q7_Ans
├── Q8_Ans
├── Q9_Ans
└── Q10_Ans
```

yaml
Copy code

- Each file corresponds to a question.  
- Ensure the folder is **shared with your Service Account** used in the script.

---

## Setup Instructions

1. **Clone the repository** or copy the project files.
2. **Install required Python packages**:

```bash
pip install streamlit pydrive2 oauth2client
```

### Create a Service Account in Google Cloud Console:

- Enable Google Drive API.
- Download the JSON key file and save it locally.
- Share the Google Drive folder with the Service Account email.

### Update app.py with:

- Path to your JSON key file.
- Your Google Drive folder ID (FOLDER_ID).

### Run the Streamlit app:

```bash
## Copy code
streamlit run app.py

## Open the URL shown in the terminal (usually http://localhost:8501) to view the dashboard.
```

### How It Works
- The app fetches all files in the shared folder.
- Checks file size and last modified timestamp.
- Updates the dashboard every 30 seconds to reflect real-time changes.

### Notes
- Ensure the Service Account has viewer or editor access to the folder.
- Only files inside the specified folder are monitored.
- File types supported: Google Docs, text files.
- For Google Docs, the script fetches the exported content size to determine updates.

### Contact
For support or questions, contact:
Email: 24f2009283@ds.study.iitm.ac.in