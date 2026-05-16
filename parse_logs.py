import re
import json

logs = []

with open('sample.log', 'r') as f:
    for line in f:
        match = re.match(r'(\d+-\d+-\d+ \d+:\d+:\d+) (\w+) (.*)', line)
        if match:
            logs.append({
                "time": match[1],
                "level": match[2],
                "message": match[3]
            })

with open('parsed_logs.json', 'w') as f:
    json.dump(logs, f, indent=2)

print("Parsing done! Check parsed_logs.json")