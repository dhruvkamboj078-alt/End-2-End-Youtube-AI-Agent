"""YouTube upload via YouTube Data API v3 + OAuth2 (resumable upload).

First run opens a browser to authorize your Google account; the token is then
cached in token.json so subsequent runs are silent.
"""
from __future__ import annotations

import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

import config


def _get_credentials() -> Credentials:
    """Load cached credentials or run the OAuth consent flow."""
    creds: Credentials | None = None

    if os.path.exists(config.YOUTUBE_TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(
            config.YOUTUBE_TOKEN_FILE, config.YOUTUBE_SCOPES
        )

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(config.GOOGLE_CLIENT_SECRETS_FILE):
                raise RuntimeError(
                    f"Missing OAuth client file: {config.GOOGLE_CLIENT_SECRETS_FILE}. "
                    "Create OAuth 'Desktop app' credentials in Google Cloud Console "
                    "and download the JSON here."
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                config.GOOGLE_CLIENT_SECRETS_FILE, config.YOUTUBE_SCOPES
            )
            creds = flow.run_local_server(port=0)
        with open(config.YOUTUBE_TOKEN_FILE, "w", encoding="utf-8") as fh:
            fh.write(creds.to_json())

    return creds


def upload_video(
    video_path: str,
    title: str,
    description: str,
    tags: list[str],
    thumbnail_path: str | None = None,
    privacy: str | None = None,
    category_id: str = "22",  # 22 = People & Blogs
) -> str:
    """Upload `video_path` to YouTube and return the new video ID."""
    creds = _get_credentials()
    youtube = build("youtube", "v3", credentials=creds)

    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags,
            "categoryId": category_id,
        },
        "status": {
            "privacyStatus": privacy or config.YOUTUBE_PRIVACY,
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(video_path, chunksize=1024 * 1024, resumable=True)
    request = youtube.videos().insert(
        part="snippet,status", body=body, media_body=media
    )

    print("[youtube] uploading...")
    video_id = None
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"[youtube] {int(status.progress() * 100)}% uploaded")
    video_id = response["id"]
    print(f"[youtube] uploaded -> https://youtu.be/{video_id}")

    # Attach the custom thumbnail (requires channel verification).
    if thumbnail_path and os.path.exists(thumbnail_path):
        try:
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(thumbnail_path, mimetype="image/jpeg"),
            ).execute()
            print("[youtube] thumbnail set")
        except HttpError as exc:
            print(f"[youtube] could not set thumbnail ({exc}). "
                  "Verify your phone number on the channel to enable custom thumbnails.")

    return video_id
