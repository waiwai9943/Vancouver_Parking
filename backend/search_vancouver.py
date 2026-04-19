import requests

def search_datasets():
    url = "https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets?where=search(title, 'parking')&limit=100"
    try:
        data = requests.get(url).json()
        for d in data.get('results', []):
            print(f"ID: {d['dataset_id']} - TITLE: {d['title']}")
    except Exception as e:
        print("Error:", e)

if __name__ == "__main__":
    search_datasets()
