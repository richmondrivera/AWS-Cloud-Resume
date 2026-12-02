#!/usr/bin/env python3
"""
Generates Richmond-Rivera.json from Richmond-Rivera.html.

Richmond-Rivera.html is the single source of truth. This script parses its
structured markup (classes and data-* attributes act as the "schema") and
writes out a JSON Resume-style file that always reflects the HTML's current
content. Run this after any edit to the HTML, or let the frontend CI/CD
pipeline run it automatically on every push.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from bs4 import BeautifulSoup

HTML_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("Richmond-Rivera.html")
JSON_PATH = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("Richmond-Rivera.json")


def text(el):
    if el is None:
        return ""
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip()


def split_list(s):
    return [p.strip() for p in s.split(",") if p.strip()]


def extract_credential_id(href):
    if not href:
        return None
    if "learn.microsoft.com" in href:
        path = urlparse(href).path.rstrip("/")
        return path.split("/")[-1] or None
    if "oracle.com" in href:
        qs = parse_qs(urlparse(href).query)
        return qs.get("id", [None])[0]
    return None


def parse(html):
    soup = BeautifulSoup(html, "lxml")
    data = {}

    intro = soup.select_one(".intro")
    name = text(intro.select_one(".name"))
    label = text(intro.select_one(".role"))
    email_link = intro.select_one('a[href^="mailto:"]')
    email = email_link["href"].replace("mailto:", "").strip() if email_link else None
    status = text(soup.select_one(".sidebar-meta .status"))
    bio_paragraphs = [text(p) for p in intro.select(".bio p")]
    summary = " ".join(bio_paragraphs)

    profiles = []
    for a in intro.select(".quick-links a"):
        href = a.get("href", "")
        if href.startswith("mailto:"):
            continue
        profiles.append({"network": text(a), "url": href})

    data["basics"] = {
        "name": name, "label": label, "email": email,
        "status": status, "summary": summary, "profiles": profiles,
    }

    recent_changes = []
    for li in soup.select("#changelog .changelog-list li"):
        t = li.select_one("time")
        span = li.select_one("span")
        recent_changes.append({"date": t["datetime"] if t else None, "description": text(span)})
    data["recent_changes"] = recent_changes

    now_building = []
    for art in soup.select("#now-building .project"):
        milestones = [{"state": li.get("data-state"), "task": text(li)} for li in art.select(".pipeline li")]
        stack_el = art.select_one(".project-stack")
        repo_el = art.select_one(".project-foot a")
        now_building.append({
            "name": text(art.select_one(".project-title")),
            "description": text(art.select_one(".project-desc")),
            "milestones": milestones,
            "stack": split_list(text(stack_el)) if stack_el else [],
            "repository": repo_el["href"] if repo_el else None,
        })
    data["now_building"] = now_building

    experience = []
    for item in soup.select("#view-experience .role-item"):
        dur = item.select_one(".role-duration")
        start = dur.get("data-start") if dur else None
        end = dur.get("data-end") if dur else None
        tools_el = item.select_one(".role-tools")
        tools_text = ""
        if tools_el:
            label_el = tools_el.select_one(".role-tools-label")
            full = text(tools_el)
            label_text = text(label_el) if label_el else ""
            tools_text = full[len(label_text):].strip() if full.startswith(label_text) else full

        entry = {
            "title": text(item.select_one(".role-title")),
            "company": text(item.select_one(".role-org")),
            "startDate": start,
            "endDate": end if end else ("Present" if "Present" in text(item.select_one(".role-when")) else None),
            "highlights": [text(li) for li in item.select(".role-points li")],
        }
        if tools_text:
            entry["tools"] = split_list(tools_text)
        experience.append(entry)
    data["experience"] = experience

    certifications = []
    for li in soup.select(".cert-list .cert"):
        meta_spans = li.select(".cert-meta span")
        issuer = text(meta_spans[0]) if len(meta_spans) > 0 else None
        level = text(meta_spans[1]) if len(meta_spans) > 1 else None
        t = li.select_one(".cert-meta time")
        verify = li.select_one(".cert-verify")
        href = verify["href"] if verify else None
        cred_id = extract_credential_id(href)

        entry = {
            "code": text(li.select_one(".code")),
            "name": text(li.select_one(".cert-name")),
            "issuer": issuer, "level": level,
            "date": t["datetime"] if t else None,
        }
        if cred_id:
            entry["credential_id"] = cred_id
        certifications.append(entry)
    data["certifications"] = certifications

    stack = {}
    for row in soup.select("#stack dl.stack > div"):
        dt, dd = row.select_one("dt"), row.select_one("dd")
        if dt and dd:
            stack[text(dt)] = split_list(text(dd))
    data["stack"] = stack

    education = []
    for li in soup.select("#education .edu-list li"):
        education.append({"degree": text(li.select_one("h3")), "institution": text(li.select_one("p"))})
    data["education"] = education

    return data


def main():
    html = HTML_PATH.read_text(encoding="utf-8")
    data = parse(html)
    JSON_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {JSON_PATH} from {HTML_PATH}")


if __name__ == "__main__":
    main()