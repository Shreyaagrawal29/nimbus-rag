
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from config import DRIVE_FOLDER_ID


BASE_DIR = Path(__file__).resolve().parent.parent

CREDENTIALS_FILE = BASE_DIR / "credentials.json"
TOKEN_FILE = BASE_DIR / "token.json"

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]


def get_drive_service():
    credentials = None

    if TOKEN_FILE.exists():
        credentials = Credentials.from_authorized_user_file(
            str(TOKEN_FILE), SCOPES
        )

    if credentials and credentials.expired and credentials.refresh_token:
        credentials.refresh(Request())

    if not credentials or not credentials.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            str(CREDENTIALS_FILE), SCOPES
        )
        credentials = flow.run_local_server(port=0)
        TOKEN_FILE.write_text(credentials.to_json())

    return build("drive", "v3", credentials=credentials)


def list_drive_folders():
    service = get_drive_service()

    results = service.files().list(
        q="mimeType='application/vnd.google-apps.folder' and trashed=false",
        fields="files(id, name)"
    ).execute()

    return results.get("files", [])



def list_files_in_folder(folder_id, folder_path=""):
    """Recursively list files and preserve their folder paths."""

    service = get_drive_service()
    all_files = []

    results = service.files().list(
        q=f"'{folder_id}' in parents and trashed=false",
        fields="files(id, name, mimeType, modifiedTime, parents, size)",
        pageSize=1000
    ).execute()

    for file in results.get("files", []):
        if file["mimeType"] == "application/vnd.google-apps.folder":
            new_path = f"{folder_path}/{file['name']}".strip("/")

            all_files.extend(
                list_files_in_folder(file["id"], new_path)
            )
        else:
            file["folder_path"] = folder_path
            all_files.append(file)

    return all_files



def get_project_files():
    return list_files_in_folder(DRIVE_FOLDER_ID)
