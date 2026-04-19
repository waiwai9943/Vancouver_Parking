from playwright.sync_api import sync_playwright

def investigate_easypark():
    print("Initiating Chromium to investigate EasyPark...")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        def handle_response(response):
            url = response.url
            if "json" in url.lower() or "api" in url.lower() or "lot" in url.lower() or "parking" in url.lower():
                try:
                    content_type = response.headers.get("content-type", "")
                    if "application/json" in content_type:
                        print("==== FOUND POTENTIAL JSON API ====")
                        print("URL:", url)
                        # Don't print massive payloads, just the keys
                        data = response.json()
                        if isinstance(data, list):
                            print(f"List of length {len(data)}, first item keys: {data[0].keys() if len(data)>0 else ''}")
                        elif isinstance(data, dict):
                            print(f"Dict keys: {data.keys()}")
                except:
                    pass

        page.on("response", handle_response)
        page.goto("https://www.easypark.ca/find-parking", wait_until="networkidle")
        browser.close()
        print("Done investigating.")

if __name__ == "__main__":
    investigate_easypark()
