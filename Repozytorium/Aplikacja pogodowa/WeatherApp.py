import sys
import requests
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox
)
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtCore import Qt

API_KEY = "ef70614bf7f3c65ef67e111e2e8131b2"  # Własny klucz z https://openweathermap.org/api
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


class WeatherApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Aplikacja pogodowa 🌦️")
        self.setGeometry(200, 200, 400, 300)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Nagłówek
        self.label_title = QLabel("Sprawdź pogodę")
        self.label_title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        self.label_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.label_title)

        # Wprowadzanie miasta
        hbox = QHBoxLayout()
        self.city_input = QLineEdit()
        self.city_input.setPlaceholderText("Wpisz nazwę miasta...")
        self.search_btn = QPushButton("Szukaj")
        self.search_btn.clicked.connect(self.get_weather)
        self.city_input.returnPressed.connect(self.get_weather)  # Enter = Szukaj
        hbox.addWidget(self.city_input)
        hbox.addWidget(self.search_btn)
        layout.addLayout(hbox)

        # Wyniki
        self.result_label = QLabel("")
        self.result_label.setFont(QFont("Arial", 12))
        self.result_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Ikona pogody
        self.icon_label = QLabel()
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(self.icon_label)
        layout.addWidget(self.result_label)

        # Styl
        self.setStyleSheet("""
            QWidget {
                background-color: #e8f0fe;
            }
            QLineEdit, QPushButton {
                font-size: 14px;
                padding: 6px;
            }
            QPushButton {
                background-color: #4a90e2;
                color: white;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #357ab8;
            }
        """)

        self.setLayout(layout)

    def get_weather(self):
        city = self.city_input.text().strip()
        if not city:
            QMessageBox.warning(self, "Błąd", "Proszę wpisać nazwę miasta.")
            return

        params = {
            "q": city,
            "appid": API_KEY,
            "units": "metric",
            "lang": "pl"
        }

        try:
            response = requests.get(BASE_URL, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()

            if data.get("cod") != 200:
                QMessageBox.warning(self, "Błąd", f"Nie znaleziono miasta: {city}")
                return

            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"].capitalize()
            country = data["sys"]["country"]
            icon_code = data["weather"][0]["icon"]

            # Pobieranie i wyświetlanie ikony
            icon_url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
            pixmap = QPixmap()
            pixmap.loadFromData(requests.get(icon_url).content)
            self.icon_label.setPixmap(pixmap)
            self.icon_label.setScaledContents(True)
            self.icon_label.setFixedSize(100, 100)

            # Tekst z wynikami
            self.result_label.setText(
                f"🌍 {city}, {country}\n🌡️ {temp}°C\n☁️ {desc}"
            )

        except requests.exceptions.RequestException as e:
            QMessageBox.critical(self, "Błąd sieci", f"Nie udało się połączyć z serwerem:\n{e}")
        except Exception as e:
            QMessageBox.critical(self, "Błąd", f"Wystąpił problem: {e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WeatherApp()
    window.show()
    sys.exit(app.exec())
