import json
import os
import glob
from dotenv import load_dotenv
from groq import Groq

# Color codes for terminal
RED = "\033[91m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
BLUE = "\033[94m"
RESET = "\033[0m"

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def detect_patterns(logs):
    patterns = {"CPU": [], "MEMORY": [], "AUTH": [], "NETWORK": [], "OTHER": []}
    for log in logs:
        msg = log["message"].lower()
        if any(k in msg for k in ["cpu", "processor", "compute"]):
            patterns["CPU"].append(log)
        elif any(k in msg for k in ["memory", "ram", "heap", "oom"]):
            patterns["MEMORY"].append(log)
        elif any(k in msg for k in ["auth", "login", "unauthorized", "forbidden", "permission"]):
            patterns["AUTH"].append(log)
        elif any(k in msg for k in ["network", "timeout", "connection", "dns"]):
            patterns["NETWORK"].append(log)
        else:
            patterns["OTHER"].append(log)
    return patterns

def color_by_level(level):
    if level == "ERROR":
        return RED
    elif level == "WARN":
        return YELLOW
    elif level == "INFO":
        return GREEN
    return BLUE

def analyze_file(filepath):
    print(f"\n{BLUE}{'='*50}{RESET}")
    print(f"{BLUE}Analyzing: {filepath}{RESET}")
    print(f"{BLUE}{'='*50}{RESET}")

    with open(filepath) as f:
        logs = json.load(f)

    # Print logs with color coding
    print(f"\n{BLUE}📋 Log Entries:{RESET}")
    for log in logs:
        color = color_by_level(log["level"])
        print(f"{color}[{log['level']}]{RESET} {log['time']} - {log['message']}")

    # Detect patterns
    patterns = detect_patterns(logs)
    print(f"\n{BLUE}🔍 Detected Patterns:{RESET}")
    for category, entries in patterns.items():
        if entries:
            print(f"{YELLOW}{category}: {len(entries)} log(s){RESET}")

    # AI Analysis
    log_text = "\n".join([f"{l['time']} {l['level']}: {l['message']}" for l in logs])

    prompt = f"""You are a cloud operations expert. Analyze these logs and provide:
1. Summary of what happened
2. Errors found and severity (LOW/MEDIUM/HIGH)
3. Suggested fix for each error
4. Which category each issue falls under: CPU / MEMORY / AUTH / NETWORK / OTHER

Logs:
{log_text}"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}]
    )

    print(f"\n{GREEN}🤖 AI Summary:{RESET}")
    print(response.choices[0].message.content)

# Find all JSON log files
log_files = glob.glob("parsed_logs*.json")

if not log_files:
    print(f"{RED}No log files found!{RESET}")
else:
    print(f"{GREEN}Found {len(log_files)} log file(s) to analyze...{RESET}")
    for filepath in log_files:
        analyze_file(filepath)

print(f"\n{GREEN}✅ Analysis complete!{RESET}")