import requests
import os
import time
import csv

from bs4 import BeautifulSoup, Tag


url = "https://www.cswe.org/accreditation/program-directory"
headers = {"User-Agent": "Northeastern Student Research Intern - muddasu.m@northeastern.edu"}

def decode_email(encoded: str) -> str:
    key = int(encoded[:2], 16)
    email = ""
    for i in range(2, len(encoded), 2):
        hex_pair = encoded[i:i+2]
        char_code = int(hex_pair, 16)
        email += chr(char_code ^ key)
    return email

def get_page_html(page_num: int) -> str:
    os.makedirs("pages", exist_ok=True)
    path = f"pages/page_{page_num}.html"
    if os.path.exists(path):
        print(f"Using cached page_{page_num}.html")
        with open(path, "r", encoding="utf-8") as f:
            html =f.read()
    else:
        print(f"Downloading page_{page_num}.html")
        response = requests.get(url, params={"page": page_num}, headers=headers, timeout=30)
        response.raise_for_status()
        html = response.text
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        time.sleep(2)  # Be polite and avoid overwhelming the server

    return html

def find_last_page(soup: BeautifulSoup) -> int:
    last_link = soup.select_one("li.pager__item--last a")
    if last_link is None:
        return 0

    href = str(last_link.get("href", ""))
    last_page = href.rsplit("page=", maxsplit=1)[-1]
    return int(last_page)

def parse_program(card: Tag) -> dict[str, str | None]:

    university_tag = card.select_one("h3.h4")

    if university_tag is not None:
        university = university_tag.get_text(strip=True)
    else:
        university = None

    state_tag = card.select_one("p.utility-sm")
    if state_tag is not None:
        state = state_tag.get_text(strip=True)
    else:
        state = None

    level_accred = card.select("p.btn-tag")

    level = level_accred[0].get_text(strip=True)
    accreditation = level_accred[1].get_text(strip=True)



    # Find the program's email address
    links = card.select("a")
    program_email = None
    for link in links:
        if "email-protection" in str(link.get("href", "")):
            new_link = str(link["href"]).split("#", 1)[1]
            program_email = decode_email(new_link)
            break
        
            
    # Find the program's website
    website = None
    for link in links:
        if "Website for" in str(link.get("aria-label", "")):
            website = str(link["href"])
            break

    # Find the Field Director's name
    field_director = None

    for link in card.select("h4.utility-xs"):
        if "Field Director" in str(link.get_text(strip=True)):
            director_tag = link.find_next_sibling("p")
            if director_tag is not None:
                field_director = str(director_tag.get_text(strip=True))
            break


    program = {
        "University": university,
        "State": state,
        "Program Level": level,
        "Accreditation Status": accreditation,
        "Program Email": program_email,
        "Website": website,
        "Field Director": field_director
        }
    return program



def main() -> None:

    programs = []
    first_page = get_page_html(0)
    soup = BeautifulSoup(first_page, "html.parser")
    last_page = find_last_page(soup)
    print(f"Last page: {last_page}")

    for page_num in range(0, last_page + 1):
        html = get_page_html(page_num)
        soup = BeautifulSoup(html, "html.parser")
        cards = soup.select("div.card-program-search-listing")        
        for card in cards:
            program = parse_program(card)
            programs.append(program)

    print(f"Total programs found: {len(programs)}")


    filtered_programs = []

    # Skip programs with no field director, since they aren't useful for recruitment
    for program in programs:
        if program["Program Level"] == "Baccalaureate" or program["Program Level"] == "Master's":
            filtered_programs.append(program)

    seen = set()
    unique_programs = []
    for program in filtered_programs:
        key = (program["Field Director"], program["University"])
        if key not in seen and program["Field Director"] is not None:
            unique_programs.append(program)
            seen.add(key)
            program["Field Director Email"] = ""

    print(f"After filtering and removing duplicates, total unique programs found: {len(unique_programs)}")


    
    with open("programs.csv", "w", encoding="utf-8", newline="") as f:

        writer = csv.DictWriter(f, fieldnames=["University", "State", "Program Level", "Accreditation Status", "Program Email", "Website", "Field Director", "Field Director Email"])
        writer.writeheader()
        writer.writerows(unique_programs)
    print("saved to programs.csv")

if __name__ == "__main__":
    main()
