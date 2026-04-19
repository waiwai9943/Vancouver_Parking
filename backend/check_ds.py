import requests
def check():
    url = "https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets?where=search(title, 'parking')&limit=20"
    data = requests.get(url).json()
    for d in data.get('results', []):
         print(d['dataset_id'], "-", d['title'])
if __name__ == '__main__':
    check()
