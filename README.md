# Meeting Assistant

A prototype bot that joins a Microsoft Teams meeting in the browser and records its audio. It is the first stage of a planned agent that will also transcribe and summarize meetings.

## What works today

- Saves a signed-in Teams session for reuse (`login_teams.py`)
- Joins a meeting as "Ahmad's AI Assistant" with camera and microphone off (`join_teams_meeting.py`)
- Records system audio to a WAV file until the meeting ends, and writes a log

## Planned

Calendar integration, Whisper transcription with speaker labels, and transcript storage. The design is described in `ai_meeting_agent_mvp_adim_adim_dokumantasyon.md` (Turkish).

## Setup

System audio recording uses WASAPI loopback, so **Windows** is recommended. On other systems the script records the default input device.

```bash
pip install -r requirements.txt playwright
playwright install chromium

python login_teams.py          # sign in once; saves auth.json
# then set the MEETING_URL environment variable to the meeting link and run:
python join_teams_meeting.py
```

## Privacy

- `auth.json` holds a live Microsoft session. Treat it like a password and do not commit it.
- Get consent from all participants before recording (GDPR / KVKK).
