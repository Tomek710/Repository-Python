import requests
import json
import base64
import os
import sys

# ======= Ścieżka bazowa - folder, gdzie leży skrypt =======

BASE_DIR = os.path.dirname(os.path.abspath(sys.argv[0]))

# ======= Pobieranie kodów =======

def download_codes():
    url = "https://restcountries.com/v3.1/all?fields=cca2"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        codes_path = os.path.join(BASE_DIR, "codes.json")
        with open(codes_path, "w", encoding="utf-8") as f:
            json.dump(data, f)

        print(f"Zapisano kody do {codes_path}")
        return data
    except requests.exceptions.RequestException as e:
        print(f"Błąd podczas pobierania kodów: {e}")
        return []

# ======= Pobieranie danych krajów =======

def download_countries(codes):
    codes_list = [c["cca2"].lower() for c in codes]
    countries = {}
    total = len(codes_list)

    for i, code in enumerate(codes_list, start=1):
        url = f"https://restcountries.com/v3.1/alpha/{code}"
        response = requests.get(url)

        if response.status_code == 200:
            data = response.json()
            entry = data[0]
            countries[entry.get("cca2", "")] = {
                "name": entry["name"]["common"],
                "capital": entry.get("capital", [""])[0],
                "region": entry.get("region", ""),
                "subregion": entry.get("subregion", ""),
                "population": entry.get("population", 0),
                "area": entry.get("area", 0.0),
                "latlng": entry.get("latlng", [0.0, 0.0]),
                "currencies": list(entry.get("currencies", {}).keys()),
                "tld": entry.get("tld", [""])[0],
            }
        print(f"({i}/{total}) Przetworzono {code.upper()}")

    countries_path = os.path.join(BASE_DIR, "countries.json")
    with open(countries_path, "w", encoding="utf-8") as f:
        json.dump(countries, f)

    print(f"Zapisano dane krajów do {countries_path}")

# ======= Pobieranie flag =======

def dump_to_file(response, file_name):
    if response.status_code == 200:
        with open(file_name, "wb") as file:
            file.write(response.content)

def download_flags(codes):
    flags_dir = os.path.join(BASE_DIR, "flags")
    os.makedirs(flags_dir, exist_ok=True)

    for dct in codes:
        code = dct["cca2"]
        print(f"Pobieranie flagi: {code}")

        png = f"https://flagsapi.com/{code}/flat/64.png"
        mini = f"https://flagsapi.com/{code}/flat/32.png"
        svg = f"https://flagcdn.com/{code.lower()}.svg"

        responsePNG = requests.get(png)
        responseMINI = requests.get(mini)
        responseSVG = requests.get(svg)

        dump_to_file(responsePNG, os.path.join(flags_dir, f"{code}.png"))
        dump_to_file(responseMINI, os.path.join(flags_dir, f"{code}_mini.png"))
        dump_to_file(responseSVG, os.path.join(flags_dir, f"{code}.svg"))

        if responsePNG.status_code == 200:
            base64_string = base64.b64encode(responsePNG.content).decode("utf-8")
            with open(os.path.join(flags_dir, f"{code}.base64"), "w") as file:
                file.write(base64_string)

# ======= Start =======

if __name__ == "__main__":
    codes = download_codes()
    if codes:
        download_countries(codes)
        download_flags(codes)
        print("Wszystko pobrane i zapisane w folderze skryptu!")
