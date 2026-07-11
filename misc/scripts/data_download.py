import requests

response = requests.get('https://www.submarinecablemap.com/api/v3/cable/cable-geo.json')
with open('public/submarine_cables.json', 'wb') as f:
    f.write(response.content)