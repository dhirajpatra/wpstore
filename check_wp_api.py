import requests
import json

api_url = 'https://api.wordpress.org/themes/info/1.1/'
params = {
    'action': 'query_themes',
    'request[per_page]': '1',
    'request[fields][description]': '1',
    'request[fields][sections]': '1',
    'request[fields][tags]': '1',
}
response = requests.get(api_url, params=params)
print(json.dumps(response.json(), indent=2))
