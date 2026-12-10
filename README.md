# BEKIUZ AI Media Manager

Python-based content studio for the **@bekiuz.company** Instagram account.

## First milestone
- Creates vertical 1080×1920 startup showcase videos.
- Builds Uzbek captions and hashtags from the project catalog.
- Saves generated MP4s and captions in `output/`.
- Can run manually or daily through GitHub Actions; generated videos are downloadable as workflow artifacts.

> Publishing is intentionally not enabled by default. Instagram auto-publishing requires an Instagram Professional account connected to a Facebook Page, Meta Graph API permissions/access token, and a publicly reachable video URL. Never put tokens in source code or commit them. We will add and test that integration after the account/API setup.

## Run locally (Windows)
1. Install Python 3.11+.
2. In PowerShell, from the repository folder:
   ```powershell
   py -m pip install -r requirements.txt
   py media_manager.py --project aqlli-ustoz
   ```
3. Find the MP4 and caption in `output/`.

## Daily workflow
GitHub Actions runs daily at 14:00 UTC (19:00 Uzbekistan time) and uploads the MP4 + caption as an artifact. You can also run it manually from **Actions → Daily Reel Draft → Run workflow**.

## Add a project
Edit `config/projects.json`. Keep each project description factual and avoid claiming features that are not live.

## Safety and quality
- Generated posts are drafts until the publishing integration is explicitly configured.
- Review every video/caption before publishing.
- Do not add passwords, access tokens, or private customer information to this repository.
