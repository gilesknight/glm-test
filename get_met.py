import json

from glm_met import fetch_met


with open('locations.json', 'r') as file:
    locations = json.load(file)

for k, v in locations.items():
    df = fetch_met(
        lat=v['lat'],
        lon=v['lon'],
        start=v['start'],
        end=v['end'],
        tz_offset=0,
        source=v['source'],
        email='you@example.com'
    )
    df.to_csv(f'met-files/{k}.csv', index=False)
