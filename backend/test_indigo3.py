from playwright.sync_api import sync_playwright
import json

def sniff_indigo():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        def handle_response(response):
            if "search" in response.url or "parks" in response.url:
                if "application/json" in response.headers.get("content-type", ""):
                    try:
                        data = response.json()
                        # If data has actual parks or items, save it
                        if isinstance(data, dict):
                            if "data" in data or "parks" in data or "items" in data or "results" in data:
                                print(f"==== FOUND HUGE DICT API ({len(str(data))} bytes) ====")
                                with open("indigo_sample.json", "w") as f:
                                    json.dump(data, f)
                        elif isinstance(data, list) and len(data) > 0:
                            print(f"==== FOUND HUGE LIST API ({len(data)} items) ====")
                            with open("indigo_sample.json", "w") as f:
                                json.dump(data, f)
                    except:
                        pass

        page.on("response", handle_response)
        
        print("Navigating to Vancouver Indigo Map...")
        # Note: Going directly to Vancouver coordinates allows the API to fire with valid bounding boxes
        page.goto("https://www.indigoneo.ca/en/map?lat=49.2827&lng=-123.1207&zoom=13", timeout=60000)
        
        # Wait for map load
        page.wait_for_timeout(10000)
        
        print("Done capturing.")
        browser.close()

if __name__ == "__main__":
    sniff_indigo()
