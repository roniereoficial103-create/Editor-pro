"""Download reference videos from the authorized Drive folder.
Requires google-api-python-client and Google Application Default Credentials
with read-only Drive access. Never commit credentials.
"""
import asyncio
import hashlib
from pathlib import Path
from agents import REFERENCE_FOLDER

def sync(folder, destination):
    import google.auth
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaIoBaseDownload
    credentials,_ = google.auth.default(scopes=["https://www.googleapis.com/auth/drive.readonly"])
    drive = build("drive","v3",credentials=credentials,cache_discovery=False)
    destination = Path(destination)
    destination.mkdir(parents=True,exist_ok=True)
    visited=set()
    files=[]
    def walk(parent):
        if parent in visited:
            return
        visited.add(parent)
        token=None
        while True:
            page=drive.files().list(q=f"'{parent}' in parents and trashed = false",
                fields="nextPageToken,files(id,name,mimeType,md5Checksum,modifiedTime)",
                pageToken=token,supportsAllDrives=True,includeItemsFromAllDrives=True).execute()
            for item in page.get("files",[]):
                if item["mimeType"]=="application/vnd.google-apps.folder":
                    walk(item["id"])
                elif item["mimeType"].startswith("video/"):
                    name=Path(item["name"]).name
                    target=destination/(item["id"]+"_"+name)
                    if target.is_file() and item.get("md5Checksum"):
                        h=hashlib.md5()
                        with target.open("rb") as f:
                            for chunk in iter(lambda:f.read(1024*1024),b""):
                                h.update(chunk)
                        if h.hexdigest()==item["md5Checksum"]:
                            files.append(str(target));continue
                    partial=target.with_suffix(target.suffix+".part")
                    try:
                        with partial.open("wb") as f:
                            download=MediaIoBaseDownload(f,drive.files().get_media(fileId=item["id"],supportsAllDrives=True))
                            done=False
                            while not done:
                                _,done=download.next_chunk()
                        partial.replace(target)
                    finally:
                        partial.unlink(missing_ok=True)
                    files.append(str(target))
            token=page.get("nextPageToken")
            if not token:break
    walk(folder)
    return files

async def sync_references(destination, folder=REFERENCE_FOLDER):
    return await asyncio.to_thread(sync,folder,destination)
