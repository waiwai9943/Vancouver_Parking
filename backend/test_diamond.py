from playwright.sync_api import sync_playwright
import json

def sniff_diamond():
    print("Initiating Chromium to sniff Diamond Parking...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        def handle_response(response):
            url = response.url.lower()
            if "json" in url or "api" in url or "location" in url or "search" in url or "parking" in url:
                try:
                    if "application/json" in response.headers.get("content-type", ""):
                        data = response.json()
                        if isinstance(data, dict) and "locations" in data:
                            print("==== FOUND DIAMOND API ====")
                            print("URL:", response.url)
                            with open("diamond_sample.json", "w") as f:
                                json.dump(data, f)
                        elif isinstance(data, list) and len(data) > 0:
                            print("==== FOUND DIAMOND LIST API ====")
                            print("URL:", response.url)
                            with open("diamond_sample.json", "w") as f:
                                json.dump(data, f)
                except:
                    pass

        page.on("response", handle_response)
        page.goto("https://www.diamondparking.ca/find-parking/", timeout=60000)
        
        # Wait for map load
        page.wait_for_timeout(5000)
        
        print("Done capturing.")
        browser.close()

if __name__ == "__main__":
    sniff_diamond()
