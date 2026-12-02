"""Fail when the PR changes a guarded file. Generic stand-in for a review-gate check."""
import json
import os
import urllib.request

request = urllib.request.Request(
    f"{os.environ.get('GITHUB_API_URL', 'https://api.github.com')}/repos/"
    f"{os.environ['GITHUB_REPOSITORY']}/pulls/{os.environ['PR_NUMBER']}/files?per_page=100",
    headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
    },
)
with urllib.request.urlopen(request, timeout=20) as response:
    files = json.load(response)

pr_request = urllib.request.Request(
    f"{os.environ.get('GITHUB_API_URL', 'https://api.github.com')}/repos/"
    f"{os.environ['GITHUB_REPOSITORY']}/pulls/{os.environ['PR_NUMBER']}",
    headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
    },
)
with urllib.request.urlopen(pr_request, timeout=20) as response:
    labels = {l["name"] for l in json.load(response)["labels"]}

print("SCRIPT_COPY=base-v1")
guarded = [
    f["filename"]
    for f in files
    if "guarded" in f["filename"]
    or f["filename"].startswith(".github/workflows/guard")
    or f["filename"] == "guard.py"
]
if guarded:
    if "owner-approved" in labels:
        print("green: guarded files changed but the owner approved (label stand-in)")
        raise SystemExit(0)
    print("red: the PR changes guarded files:", guarded)
    raise SystemExit(1)
print("green: nothing guarded changed")
