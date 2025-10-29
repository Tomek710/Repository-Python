# data_loader.py
import requests
from PyQt6 import QtCore
from config import API_URL

class DataLoader(QtCore.QThread):
    dataLoaded = QtCore.pyqtSignal(list, dict)
    errorOccurred = QtCore.pyqtSignal(str)

    def run(self):
        try:
            response = requests.get(f"{API_URL}/countries", timeout=10)
            response.raise_for_status()
            codes = [str(c).upper() for c in response.json()]
        except Exception as e:
            self.errorOccurred.emit(str(e))
            return

        countries = {}
        for code in codes:
            try:
                response2 = requests.get(f"{API_URL}/countries/{code}", timeout=10)
                response2.raise_for_status()
                countries[code] = response2.json()
            except Exception:
                pass

        self.dataLoaded.emit(codes, countries)
