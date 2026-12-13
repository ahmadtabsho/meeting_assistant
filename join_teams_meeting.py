from playwright.sync_api import sync_playwright
import time
import threading
import queue
import datetime
import os
import logging
import sys
try:
    import sounddevice as sd
    import soundfile as sf
except Exception:
    sd = None
    sf = None

MEETING_URL = os.environ.get("MEETING_URL", "")
if not MEETING_URL:
    sys.exit("Set the MEETING_URL environment variable to your Teams meeting link.")

# Setup logging to both file and console
log_timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
log_filename = f"meeting_log_{log_timestamp}.txt"

# Create logger
logger = logging.getLogger('meeting_assistant')
logger.setLevel(logging.DEBUG)

# File handler
fh = logging.FileHandler(log_filename, encoding='utf-8')
fh.setLevel(logging.DEBUG)

# Console handler
ch = logging.StreamHandler(sys.stdout)
ch.setLevel(logging.DEBUG)

# Formatter
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
fh.setFormatter(formatter)
ch.setFormatter(formatter)

# Add handlers to logger
logger.addHandler(fh)
logger.addHandler(ch)

# Custom print function that logs to both console and file
def log_print(message):
    logger.info(message)
    print(message)

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=False,
        args=[
            "--disable-blink-features=AutomationControlled"
        ]
    )

    context = browser.new_context(storage_state="auth.json")
    page = context.new_page()

    # Handle any browser dialogs (like "Open Microsoft Teams?")
    def handle_dialog(dialog):
        log_print(f"🔔 Browser dialog detected: {dialog.message}")
        dialog.dismiss()  # Click Cancel on the dialog
        log_print("❌ Dialog dismissed")

    page.on("dialog", handle_dialog)

    log_print("🚪 Opening meeting page...")
    page.goto(MEETING_URL)
    
    # Wait for page to stabilize after dialog handling
    time.sleep(2)
    
    # Grant microphone permission if requested
    time.sleep(1)
    try:
        page.context.grant_permissions(["microphone"])
        log_print("🎙️ Microphone permission granted")
    except:
        log_print("ℹ️ Microphone permission may already be granted")
    
    # Grant camera permission if requested
    time.sleep(1)
    try:
        page.context.grant_permissions(["camera"])
        log_print("📷 Camera permission granted")
    except:
        log_print("ℹ️ Camera permission may already be granted")
    
    # Select "Continue on this browser" option
    time.sleep(2)
    try:
        page.click('button:has-text("Continue on this browser")', timeout=10000)
        log_print("🌐 'Continue on this browser' selected")
    except:
        log_print("⚠️ 'Continue on this browser' button not found, continuing...")
    time.sleep(2)
    try:
        name_input = page.locator('input[placeholder*="name" i]').first
        name_input.fill("Ahmad's AI Assistant")
        log_print("📝 Name filled: Ahmad's AI Assistant")
    except:
        log_print("⚠️ Name field not found")
    
    # Set audio option - select "Don't use audio"
    time.sleep(1)
    try:
        page.click('button:has-text("Don\'t use audio")', timeout=10000)
        log_print("🔇 Audio disabled - 'Don't use audio' selected")
    except:
        log_print("⚠️ 'Don't use audio' button not found")
    
    # Turn off camera - toggle the switch
    time.sleep(1)
    try:
        camera_toggle = page.locator('input[data-tid="toggle-video"]')
        camera_toggle.click()
        log_print("📷 Camera turned off")
    except:
        log_print("⚠️ Camera toggle not found")
    
    # Turn off microphone - toggle the switch
    time.sleep(1)
    try:
        mic_toggle = page.locator('input[data-tid="toggle-mute"]')
        mic_toggle.click()
        log_print("🎙️ Microphone turned off")
    except:
        log_print("⚠️ Microphone toggle not found")
    
    # Join the meeting
    time.sleep(1)
    page.click('button:has-text("Join now")')
    log_print("✅ Join clicked, waiting...")

    # --- Recording support (attempt WASAPI loopback on Windows) ---
    recording = {"thread": None}
    recording_queue = queue.Queue()
    stop_recording_flag = threading.Event()

    def _record_loopback(filename="meeting_recording.wav", samplerate=44100, channels=2):
        if sd is None or sf is None:
            log_print("⚠️ sounddevice/soundfile not installed; recording disabled. Update requirements.txt.")
            return
        try:
            # Try to use WASAPI loopback (Windows)
            wasapi_settings = None
            try:
                wasapi_settings = sd.WasapiSettings(loopback=True)
            except Exception:
                wasapi_settings = None

            device = None
            if wasapi_settings is not None:
                device = sd.default.device[1] if isinstance(sd.default.device, (list, tuple)) else sd.default.device

            def callback(indata, frames, time_info, status):
                if status:
                    log_print(f"⚠️ Recording status: {status}")
                recording_queue.put(indata.copy())

            with sf.SoundFile(filename, mode='w', samplerate=samplerate, channels=channels, subtype='PCM_16') as file:
                if wasapi_settings is not None:
                    stream = sd.InputStream(samplerate=samplerate, device=device, channels=channels, callback=callback, dtype='int16', extra_settings=wasapi_settings)
                else:
                    # Fallback: use default input device (may be microphone)
                    stream = sd.InputStream(samplerate=samplerate, channels=channels, callback=callback, dtype='int16')
                with stream:
                    log_print(f"⏺️ Recording started -> {filename}")
                    while not stop_recording_flag.is_set():
                        try:
                            data = recording_queue.get(timeout=0.5)
                            file.write(data)
                        except queue.Empty:
                            continue
            log_print(f"⏹️ Recording stopped: {filename}")
        except Exception as e:
            log_print(f"❌ Recording error: {e}")

    def start_recording():
        stop_recording_flag.clear()
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = os.path.join(os.getcwd(), f"meeting_{timestamp}.wav")
        recording["thread"] = threading.Thread(target=_record_loopback, args=(filename,))
        recording["thread"].daemon = True
        recording["thread"].start()

    def stop_recording():
        stop_recording_flag.set()
        th = recording.get("thread")
        if th:
            th.join(timeout=5)

    # Simple check for being in a meeting - wait for "Leave" button
    try:
        # If call UI appears within 20s, start recording
        page.wait_for_selector('button:has-text("Leave")', timeout=20000)
        log_print("🔎 In meeting - starting recording")
        start_recording()
    except Exception:
        log_print("ℹ️ Meeting UI not found; recording not started")

    # Wait - stay in meeting
    try:
        # Poll for leave button; if removed, stop recording
        while True:
            try:
                # check every 5 seconds
                page.wait_for_selector('button:has-text("Leave")', timeout=5000)
                time.sleep(5)
            except Exception:
                log_print("🔔 Left meeting or 'Leave' button disappeared")
                break
    finally:
        stop_recording()
        log_print("✅ Recording closed and script ending")
        log_print(f"📋 Log saved to: {log_filename}")
