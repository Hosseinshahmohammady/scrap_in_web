from django.http import HttpResponse
from django.shortcuts import render
from bs4 import BeautifulSoup
import requests

def form_input(request):
    return render(request, 'scraping/scrap_company.html')

def scrap_company(request):
    USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/44.0.2403.157 Safari/537.36"
    LANGUAGE = 'en-US,en;q=0.5'

    session = requests.Session()
    session.headers['User-Agent'] = USER_AGENT
    session.headers['Accept-Language'] = LANGUAGE
    session.headers['Content-Language'] = LANGUAGE

    company_name = request.GET.get("company")
    page_title = company_name.replace(" ", "_")
    url = f'https://en.wikipedia.org/wiki/{page_title}'

    
    try:
        html_content = session.get(url, timeout=10).text
    except Exception as e:
        return HttpResponse(f"Error fetching page: {e}")

    soup = BeautifulSoup(html_content, "html.parser")

    name_tag = soup.find('h1', class_='firstHeading')
    company_title = name_tag.get_text(strip=True) if name_tag else "Not available"

    logo_tag = soup.find('img', class_='mw-file-element')
    logo_url = "https:" + logo_tag['src'] if logo_tag else None

    paragraphs = soup.find_all('p')
    description_lines = []
    for p in paragraphs:
        text = p.get_text(strip=True)
        if text:
            description_lines.append(text)
        if len(description_lines) >= 10:
            break

    infobox = soup.find("table", {"class": "infobox"})
    info = {}
    logo_url = None
    if infobox:
        img_tag = infobox.find("img")
        if img_tag and img_tag.get("src"):
            logo_url = "https:" + img_tag["src"]
        for row in infobox.find_all("tr"):
            header = row.find("th")
            value = row.find("td")
            if header and value:
                key = header.get_text(strip=True)
                val = value.get_text(" ", strip=True)
                info[key] = val

    important_fields = ["Founded", "Founder", "Founders", "Founded by", "CEO", "Key people", "Key person", "Owner"]
    extracted = {field: info[field] for field in important_fields if field in info}
    
    
    html_output = f"<h2>{company_title}</h2>"
    if logo_url:
        html_output += f'<img src="{logo_url}" alt="Logo" style="max-width:200px;"><br>'
    html_output += "<h3>Summary (first 10 lines)</h3><ul>"
    for line in description_lines:
        html_output += f"<li>{line}</li>"
    html_output += "</ul>"

    html_output += "<h3>Key Details</h3><ul>"
    for k, v in extracted.items():
        html_output += f"<li><strong>{k}:</strong> {v}</li>"
    html_output += "</ul>"

    return render(request, "scraping/scrap_output.html", {"table": html_output})
