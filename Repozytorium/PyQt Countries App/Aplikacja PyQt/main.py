# main.py
import sys
from PyQt6 import QtWidgets
from country_browser import CountryBrowser

def main():
    app = QtWidgets.QApplication(sys.argv)
    window = CountryBrowser()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()