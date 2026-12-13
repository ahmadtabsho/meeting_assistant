from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=False,
        args=[
            "--disable-blink-features=AutomationControlled"
        ]
    )

    context = browser.new_context()
    page = context.new_page()

    print("🔐 Teams login sayfası açılıyor...")
    page.goto("https://teams.microsoft.com")

    print("👉 Microsoft hesabınla GİRİŞ YAP")
    print("👉 'Stay signed in?' → YES")
    print("👉 Teams ana ekranı GELİNCE bu terminale dön ve ENTER'a bas")
    input()

    context.storage_state(path="auth.json")
    print("✅ auth.json kaydedildi")

    browser.close()
