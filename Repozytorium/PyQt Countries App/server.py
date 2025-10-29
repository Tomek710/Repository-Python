from flask import Flask, jsonify, abort, send_file
import json
import os
import subprocess

app = Flask(__name__)

# ======= Najpierw sprawdzamy wymagane pliki i folder =======
required_files = ["codes.json", "countries.json"]
required_folder = "flags"

missing = False
for f in required_files:
    if not os.path.exists(f):
        missing = True
if not os.path.exists(required_folder):
    missing = True

if missing:
    print("Brakuje plików lub folderu 'flags', uruchamiam DOWNLOADER.py ...")
    subprocess.run(["python", "DOWNLOADER.py"], check=True)

# ======= Wczytywanie danych =======
with open("./codes.json", "r", encoding="utf-8") as f:
    data = json.load(f)
    countryCodes = [codeDict["cca2"] for codeDict in data]

with open("./countries.json", "r", encoding="utf-8") as f:
    countries = json.load(f)

currenciesByCode = {}
for countryCode, country in countries.items():
    for currencyCode in country.get("currencies", []):
        if currencyCode not in currenciesByCode:
            currenciesByCode[currencyCode] = {
                "code": currencyCode,
                "countries": []
            }
        currenciesByCode[currencyCode]["countries"].append(countryCode)

# ======= Obsługa błędów =======
@app.errorhandler(404)
def notFound(error):
    return jsonify({
        "error": {
            "code": 404,
            "message": "Not Found"
        }
    }), 404

@app.errorhandler(400)
def badRequest(error):
    return jsonify({
        "error": {
            "code": 400,
            "message": "Bad Request"
        }
    }), 400

@app.errorhandler(500)
def internalError(error):
    return jsonify({
        "error": {
            "code": 500,
            "message": "Internal Server Error"
        }
    }), 500

# ======= Endpointy =======
@app.route("/countries")
def getCountries():
    return jsonify(countryCodes)

@app.route("/countries/<code>")
def getCountry(code):
    code = code.upper()
    if code in countries:
        return jsonify(countries[code])
    else:
        abort(404)

@app.route("/countries/<code>/flag/png")
def getCountryFlagPng(code):
    fileName = f"flags/{code.upper()}.png"
    if os.path.exists(fileName):
        return send_file(fileName, mimetype="image/png")
    abort(404)

@app.route("/countries/<code>/flag/png/mini")
def getCountryFlagPngMini(code):
    fileName = f"flags/{code.upper()}_mini.png"
    if os.path.exists(fileName):
        return send_file(fileName, mimetype="image/png")
    abort(404)

@app.route("/countries/<code>/flag/svg")
def getCountryFlagSvg(code):
    fileName = f"flags/{code.upper()}.svg"
    if os.path.exists(fileName):
        return send_file(fileName, mimetype="image/svg+xml")
    abort(404)

@app.route("/countries/<code>/flag/base64")
def getCountryFlagBase64(code):
    code = code.upper()
    base64Path = os.path.join("flags", f"{code}.base64")
    if os.path.exists(base64Path):
        with open(base64Path, "r", encoding="utf-8") as f:
            base64Data = f.read().strip()
        return jsonify({
            "code": code,
            "base64": base64Data
        })
    else:
        abort(404)

@app.route("/currencies")
def getCurrencies():
    return jsonify(currenciesByCode)

@app.route("/currencies/<currencyCode>")
def getCurrency(currencyCode):
    currencyCode = currencyCode.upper()
    if currencyCode in currenciesByCode:
        return jsonify(currenciesByCode[currencyCode])
    else:
        abort(404)

@app.route("/region")
def getRegions():
    regions = sorted({country.get("region", "") for country in countries.values() if country.get("region")})
    return jsonify(regions)

@app.route("/region/<region>")
def getRegionDetails(region):
    regionLower = region.lower()
    matchingCountries = {code: country for code, country in countries.items()
                          if country.get("region", "").lower() == regionLower}
    if not matchingCountries:
        abort(404)
    regionName = next(iter(matchingCountries.values())).get("region", "")
    subregions = sorted({country.get("subregion", "") for country in matchingCountries.values() if country.get("subregion")})
    countryCodesList = sorted(matchingCountries.keys())
    return jsonify({
        "name": regionName,
        "subregions": subregions,
        "countries": countryCodesList
    })

@app.route("/subregion")
def getSubregions():
    subregions = sorted({country.get("subregion", "") for country in countries.values() if country.get("subregion")})
    return jsonify(subregions)

@app.route("/subregion/<subregion>")
def getSubregionDetails(subregion):
    subregionLower = subregion.lower()
    matchingCountries = {code: country for code, country in countries.items()
                          if country.get("subregion", "").lower() == subregionLower}
    if not matchingCountries:
        abort(404)
    subregionName = next(iter(matchingCountries.values())).get("subregion", "")
    regionName = next(iter(matchingCountries.values())).get("region", "")
    countryCodesList = sorted(matchingCountries.keys())
    return jsonify({
        "name": subregionName,
        "region": regionName,
        "countries": countryCodesList
    })

# ======= Start =======
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
