import requests
import re

html = requests.get("https://www.easypark.ca/find-parking/locations-and-lot-information/lot-details/535-hornby-st").text
print("HTML Size:", len(html))

# Look for standard float GPS coordinate pairs (e.g. 49.xxx, -123.xxx) in the raw HTML
matches = re.findall(r'(49\.\d+)[^\d-]+(-123\.\d+)', html)
if matches:
    print("Coordinates found in details page:", set(matches))
else:
    print("No coordinates found in details page via regex.")

# What about the main find-parking map data?
main_html = requests.get("https://www.easypark.ca/find-parking").text
print("Main HTML Size:", len(main_html))
matches_main = re.findall(r'(49\.\d+)[^\d-]+(-123\.\d+)', main_html)
print("Unique coordinates found on main page:", len(set(matches_main)))
