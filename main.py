from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import requests
from bs4 import BeautifulSoup

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_URL_SEARCH = "http://digitalcollection.uthm.edu.my/global-search"
BASE_URL_DETAIL = "http://digitalcollection.uthm.edu.my"


@app.get("/search")
def search_papers(query: str = Query(..., description="Course code or keyword")):
    url = f"{BASE_URL_SEARCH}?query={query}"
    response = requests.get(url)

    if response.status_code != 200:
        return {"error": "Failed to fetch data from UTHM Digital Collection"}

    soup = BeautifulSoup(response.text, "html.parser")
    items = soup.find_all("div", {"class": "list-group-item"})

    if not items:
        return {"error": "No results found"}

    results = []
    for item in items:
        heading = item.find("div", {"class": "list-group-item-heading"})
        if not heading:
            continue

        title_tag = heading.find("a")
        title = title_tag.text.strip() if title_tag else ""
        link_full = title_tag['href'] if title_tag else ""
        handle = link_full.replace("/handle/", "") if link_full else ""
        author_tag = heading.find("span", {"class": "text-muted"})
        author = author_tag.text.strip() if author_tag else ""

        results.append({
            "title": title,
            "handle": handle, 
            "author": author
        })

    return {"query": query, "results": results}


@app.get("/detail")
def detail_paper(handle: str = Query(..., description="Example: 123456789/16175")):
    """
    Get detail + download link from default handle page (no full mode).
    """
    url = f"{BASE_URL_DETAIL}/handle/{handle}"
    response = requests.get(url)

    if response.status_code != 200:
        return {"error": f"Failed to fetch detail: {response.status_code}"}

    soup = BeautifulSoup(response.text, "html.parser")
    wrapper = soup.find("div", id="wrapperDisplayItem")

    if not wrapper:
        return {"error": "Detail section not found"}

    # ─── Metadata scraping (table.itemDisplayTable) ─────
    data = {}
    table = wrapper.find("table", class_="itemDisplayTable")
    if table:
        rows = table.find_all("tr")
        for row in rows:
            label = row.find("td", class_="metadataFieldLabel")
            value = row.find("td", class_="metadataFieldValue")
            if label and value:
                key = label.get_text(strip=True).replace(":", "")
                val = value.get_text(" ", strip=True)
                data[key] = val

    # ─── Files scraping ────────────────────────────────
    files = []
    panel = wrapper.find("div", class_="panel panel-default")
    if panel:
        rows = panel.find_all("tr")[1:]  # skip header row
        for row in rows:
            cols = row.find_all("td")
            if len(cols) >= 4:
                file_tag = cols[0].find("a")
                file_link = file_tag["href"] if file_tag else None
                files.append({
                    "file": file_tag.get_text(strip=True) if file_tag else None,
                    "link": f"{BASE_URL_DETAIL}{file_link}" if file_link else None,
                    "size": cols[2].get_text(strip=True),
                    "format": cols[3].get_text(strip=True)
                })

    data["files"] = files

    return {"handle": handle, "detail": data}
