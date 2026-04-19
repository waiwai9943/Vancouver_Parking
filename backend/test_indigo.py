from playwright.sync_api import sync_playwright

def sniff_indigo():
    print("Initiating Chromium to sniff Indigo Neo...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        def handle_response(response):
            url = response.url.lower()
            if "json" in url or "api" in url or "car-park" in url or "search" in url or "map" in url:
                try:
                    if "application/json" in response.headers.get("content-type", ""):
                        print("==== FOUND API RESPONSE ====")
                        print("URL:", response.url)
                        data = response.json()
                        if isinstance(data, dict):
                            print("Dict keys:", data.keys())
                        elif isinstance(data, list) and len(data) > 0:
                            print(f"List of len {len(data)}, first item keys:", data[0].keys())
                except:
                    pass

        page.on("response", handle_response)
        page.goto("https://www.indigoneo.ca/en/map", wait_until="networkidle")
        
        # Wait for the map to fully populate
        page.wait_for_timeout(5000)
        
        print("Done sniffing.")
        browser.close()

if __name__ == "__main__":
    sniff_indigo()
