# Assignment 7
# Name: Tanjim Ahmed Al Zabeer

import json
from pathlib import Path
import urllib.request

API_URL = "https://restcountries.com/v3.1/name/bangladesh?fullText=true"
OUTPUT_FILE = Path(__file__).resolve().with_name("bangladesh_details.txt")


def fetch_bangladesh_details():
    request = urllib.request.Request(
        API_URL,
        headers={"User-Agent": "Mozilla/5.0"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        countries = json.load(response)

    if not countries:
        raise ValueError("No country data returned by API.")

    country = countries[0]
    capitals = country.get("capital", [])
    currencies = list(country.get("currencies", {}).keys())
    languages = list(country.get("languages", {}).values())

    return {
        "Country Name": country.get("name", {}).get("common", "N/A"),
        "Official Name": country.get("name", {}).get("official", "N/A"),
        "Capital City": capitals[0] if capitals else "N/A",
        "Region": country.get("region", "N/A"),
        "Subregion": country.get("subregion", "N/A"),
        "Area (sq km)": country.get("area", "N/A"),
        "Population": country.get("population", "N/A"),
        "Currency": ", ".join(currencies) if currencies else "N/A",
        "Language": ", ".join(languages) if languages else "N/A",
    }


def write_details_to_file(details):
    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        file.write("Field\t\t\tValue\n")
        file.write("--------------------------------------------\n")
        for key, value in details.items():
            file.write(f"{key}\t{value}\n")


def main():
    details = fetch_bangladesh_details()
    write_details_to_file(details)
    print(f"Bangladesh information saved to '{OUTPUT_FILE.name}'.")


if __name__ == "__main__":
    main()
