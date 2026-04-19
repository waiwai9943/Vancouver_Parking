from playwright.sync_api import sync_playwright

def test_indigo_api():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        def handle_response(response):
            try:
                if "json" in response.headers.get("content-type", ""):
                    url = response.url.lower()
                    if "indigo-ca" in url or "api" in url:
                        print(f"\n[API FOUND] {response.url}")
                        if ("getmultiplerates" in url or "park" in url) and not "google" in url:
                            data = response.json()
                            import json
                            if 'd' in data:
                                parsed = json.loads(data['d'])
                                if len(parsed) > 0:
                                    print(f"\n[FIRST PARSED ITEM KEYS]: {list(parsed[0].keys())}")
                                    print(f"[FIRST PARSED ITEM PREVIEW]: {str(parsed[0])[:800]}")
            except Exception as e:
                pass
        
        page.on("response", handle_response)
        
        print("Navigating to IndigoNeo...")
        page.goto("https://www.indigoneo.ca/en/map", timeout=60000)
        page.wait_for_timeout(5000)
        
        print("Searching Vancouver...")
        page.fill("#react-select-2-input", "Vancouver, BC, Canada")
        page.wait_for_timeout(2000)
        page.keyboard.press("Enter")
        page.wait_for_timeout(8000)
        
        browser.close()

if __name__ == "__main__":
    test_indigo_api()
