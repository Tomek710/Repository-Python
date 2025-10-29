import os
import requests
from PyQt6 import QtCore, QtGui, QtWidgets
from config import APP_TITLE, FLAGS_DIR, API_URL
from data_loader import DataLoader

class CountryBrowser(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(APP_TITLE)
        self.resize(1000, 560)

        if not os.path.exists(FLAGS_DIR):
            try:
                os.makedirs(FLAGS_DIR, exist_ok=True)
            except Exception:
                pass

        self.codes = []
        self.countries = {}
        self.buildUi()
        self.connectSignals()

        self.loaderThread = None
        self.loadDataAsync()

    def buildUi(self):
        layout = QtWidgets.QHBoxLayout(self)

        
        leftVBox = QtWidgets.QVBoxLayout()
        toolbar = QtWidgets.QHBoxLayout()
        self.btnRefresh = QtWidgets.QPushButton("Zaktualizuj bazę")
        self.btnSearch = QtWidgets.QPushButton("Wyszukaj")
        self.btnExit = QtWidgets.QPushButton("Zakończ")
        toolbar.addWidget(self.btnRefresh)
        toolbar.addWidget(self.btnSearch)
        toolbar.addWidget(self.btnExit)
        toolbar.addStretch()
        leftVBox.addLayout(toolbar)

        self.listCountries = QtWidgets.QListWidget()
        self.listCountries.setMinimumWidth(260)
        leftVBox.addWidget(self.listCountries)
        layout.addLayout(leftVBox, 1)

        
        rightVBox = QtWidgets.QVBoxLayout()

        self.groupDane = QtWidgets.QGroupBox("Dane")
        self.groupDane.setVisible(True)
        mainDaneLayout = QtWidgets.QVBoxLayout(self.groupDane)

        gDaneLayout = QtWidgets.QHBoxLayout()

        groupBasic = QtWidgets.QGroupBox("Główne", self.groupDane)

        basicLayout = QtWidgets.QFormLayout(groupBasic)
        self.lblName = QtWidgets.QLabel("<tutaj nazwa kraju>", groupBasic)
        self.lblName.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignVCenter)

        self.lblCode = QtWidgets.QLabel("<tutaj kod>", groupBasic)
        self.lblCode.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignVCenter)
        basicLayout.addRow("Nazwa", self.lblName)
        basicLayout.addRow("Kod ISO-3166-1 alfa-2", self.lblCode)
        gDaneLayout.addWidget(groupBasic)

        self.flagFrame = QtWidgets.QFrame(self.groupDane)
        self.flagFrame.setFixedSize(220, 120)
        self.flagFrame.setFrameShape(QtWidgets.QFrame.Shape.Box)
        self.flagFrame.setLineWidth(1)
        flagLayout = QtWidgets.QVBoxLayout(self.flagFrame)
        flagLayout.setContentsMargins(6, 6, 6, 6)
        self.lblFlag = QtWidgets.QLabel(self.flagFrame)
        self.lblFlag.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.lblFlag.setScaledContents(True)
        flagLayout.addWidget(self.lblFlag)
        gDaneLayout.addWidget(self.flagFrame)

        mainDaneLayout.addLayout(gDaneLayout)

        groupDetails = QtWidgets.QGroupBox("Szczegóły", self.groupDane)
        gDetailsMainLayout = QtWidgets.QVBoxLayout()

        gDetailsTop = QtWidgets.QHBoxLayout()
        formLeft = QtWidgets.QFormLayout()
        self.lblCapital = QtWidgets.QLabel("<tutaj nazwa stolicy>", groupDetails)
        self.lblCapital.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignVCenter)
        self.lblRegion = QtWidgets.QLabel("<tutaj rejon>", groupDetails)
        self.lblRegion.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignVCenter)
        self.lblSubregion = QtWidgets.QLabel("<tutaj subrejon>", groupDetails)
        self.lblSubregion.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignVCenter)
        self.lblPopulation = QtWidgets.QLabel("<tutaj ludność>", groupDetails)
        self.lblPopulation.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignVCenter)

        formLeft.addRow("Stolica", self.lblCapital)
        formLeft.addRow("Rejon", self.lblRegion)
        formLeft.addRow("Subrejon", self.lblSubregion)
        formLeft.addRow("Ludność", self.lblPopulation)
        gDetailsTop.addLayout(formLeft, 2)

        groupGeo = QtWidgets.QGroupBox("Pozycja geograficzna", groupDetails)
        geoLayout = QtWidgets.QFormLayout()
        self.lblLat = QtWidgets.QLabel("<lat>", groupGeo)
        self.lblLat.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignVCenter)
        self.lblLon = QtWidgets.QLabel("<long>", groupGeo)
        self.lblLon.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignVCenter)
        geoLayout.addRow("Długość", self.lblLon)
        geoLayout.addRow("Szerokość", self.lblLat)
        groupGeo.setLayout(geoLayout)
        gDetailsTop.addWidget(groupGeo, 1)

        gDetailsMainLayout.addLayout(gDetailsTop)

        domainsAndCurrency = QtWidgets.QHBoxLayout()

        domainsLayout = QtWidgets.QVBoxLayout()
        lblDomains = QtWidgets.QLabel("Domeny", groupDetails)
        self.listDomains = QtWidgets.QListWidget(groupDetails)
        domainsLayout.addWidget(lblDomains)
        domainsLayout.addWidget(self.listDomains)
        domainsAndCurrency.addLayout(domainsLayout, 1)

        currencyLayout = QtWidgets.QVBoxLayout()
        lblCurrency = QtWidgets.QLabel("Waluty", groupDetails)
        self.listCurrency = QtWidgets.QListWidget(groupDetails)
        currencyLayout.addWidget(lblCurrency)
        currencyLayout.addWidget(self.listCurrency)
        domainsAndCurrency.addLayout(currencyLayout, 1)

        gDetailsMainLayout.addLayout(domainsAndCurrency)
        groupDetails.setLayout(gDetailsMainLayout)
        mainDaneLayout.addWidget(groupDetails)

        rightVBox.addWidget(self.groupDane)
        layout.addLayout(rightVBox, 3)

    def connectSignals(self):
        self.btnRefresh.clicked.connect(self.loadDataAsync)
        self.listCountries.itemClicked.connect(self.onCountrySelected)
        self.btnExit.clicked.connect(QtWidgets.QApplication.quit)
        self.btnSearch.clicked.connect(self.showSearchDialog)

    def loadDataAsync(self):
        self.btnRefresh.setEnabled(False)
        self.btnRefresh.setText("Pobieranie...")
        self.btnSearch.setEnabled(False)
        self.listCountries.setEnabled(False)

        self.loaderThread = DataLoader()
        self.loaderThread.dataLoaded.connect(self.onDataLoaded)
        self.loaderThread.errorOccurred.connect(self.onDataError)
        self.loaderThread.finished.connect(self.onLoaderFinished)
        self.loaderThread.start()

    def onDataLoaded(self, codes, countries):
        self.codes = codes or []
        self.countries = countries or {}
        self.populateCountriesList()
        if not self.codes and not self.countries:
            QtWidgets.QMessageBox.warning(self, "Błąd", "Nie udało się pobrać danych.")
        else:
            QtWidgets.QMessageBox.information(self, "Sukces", "Dane zostały załadowane.")

    def onDataError(self, msg):
        QtWidgets.QMessageBox.warning(self, "Błąd", f"Nie udało się pobrać danych z serwera:\n{msg}")

    def onLoaderFinished(self):
        self.btnRefresh.setEnabled(True)
        self.btnRefresh.setText("Zaktualizuj bazę")
        self.btnSearch.setEnabled(True)
        self.listCountries.setEnabled(True)

    def populateCountriesList(self):
        self.listCountries.clear()
        items = []

        if self.countries:
            for code, country in self.countries.items():
                name = (country or {}).get("name", "<brak nazwy>")
                items.append((code.upper(), f"{code.upper()} - {name}"))
        else:
            for code in self.codes:
                items.append((code.upper(), code.upper()))

        def sortKey(item):
            code, display = item
            name = ""
            country = self.countries.get(code, {})
            if isinstance(country, dict):
                name = str(country.get("name") or "")
            if not name:
                name = display.split(" - ", 1)[-1] if " - " in display else display
            return name.lower()

        items.sort(key=sortKey)

        for code, display in items:
            it = QtWidgets.QListWidgetItem(display)
            it.setData(QtCore.Qt.ItemDataRole.UserRole, code)
            self.listCountries.addItem(it)

    def showSearchDialog(self):
        modes = ["Kod ISO-3166-1 alfa-2", "Waluta (kod 3-literowy)", "Region"]
        mode, ok = QtWidgets.QInputDialog.getItem(
            self, "Wyszukaj", "Wybierz tryb wyszukiwania:", modes, 0, False
        )
        if not ok:
            return

        if mode == modes[0]:
            self.searchByCode()
        elif mode == modes[1]:
            self.searchByCurrency()
        elif mode == modes[2]:
            self.searchByRegion()

    def searchByCode(self):
        text, ok = QtWidgets.QInputDialog.getText(
            self, "Wyszukaj po kodzie", "Podaj kod ISO-3166-1 alfa-2:"
        )
        if not ok or not text.strip():
            return
        code = text.strip().upper()
        if code in self.countries:
            self.selectCountryByCode(code)
        else:
            QtWidgets.QMessageBox.information(self, "Wyszukiwanie", "Nie znaleziono kraju o podanym kodzie.")

    def searchByCurrency(self):
        currencyCode, ok = QtWidgets.QInputDialog.getText(
            self, "Wyszukaj po walucie", "Podaj kod waluty (3 litery):"
        )
        if not ok or not currencyCode:
            return

        currencyCode = currencyCode.strip().upper()
        matchingCountries = []

        for code, data in self.countries.items():
            currencies = data.get("currencies", [])

            if not currencies:
                continue

            if isinstance(currencies, dict):
                for curCode in currencies.keys():
                    if str(curCode).upper() == currencyCode:
                        matchingCountries.append(code)
            elif isinstance(currencies, list):
                for cur in currencies:
                    if str(cur).upper() == currencyCode:
                        matchingCountries.append(code)
            elif isinstance(currencies, str):
                if currencies.upper() == currencyCode:
                    matchingCountries.append(code)

        if not matchingCountries:
            QtWidgets.QMessageBox.information(self, "Wyszukaj", "Nie znaleziono pasujących krajów.")
            return

        if len(matchingCountries) == 1:
            self.selectCountryByCode(matchingCountries[0])
        else:
            countryNames = [f"{c} - {self.countries.get(c, {}).get('name', '<brak nazwy>')}" for c in matchingCountries]
            item, ok = QtWidgets.QInputDialog.getItem(
                self, "Wybierz kraj", "Znaleziono kilka krajów:", countryNames, 0, False
            )
            if ok and item:
                selectedCode = item.split(" - ")[0]
                self.selectCountryByCode(selectedCode)

    def searchByRegion(self):
        text, ok = QtWidgets.QInputDialog.getText(
            self, "Wyszukaj po regionie", "Podaj nazwę regionu:"
        )
        if not ok or not text.strip():
            return
        regionName = text.strip().lower()

        matches = []
        for code, data in self.countries.items():
            regionVal = (data.get("region") or "").strip().lower()
            if regionVal == regionName:
                matches.append((code, data.get("name", "<brak nazwy>")))

        self.handleMultipleMatches(matches)

    def handleMultipleMatches(self, matches):
        if not matches:
            QtWidgets.QMessageBox.information(self, "Wyszukiwanie", "Nie znaleziono pasujących krajów.")
            return

        if len(matches) == 1:
            self.selectCountryByCode(matches[0][0])
            return

        dialog = QtWidgets.QDialog(self)
        dialog.setWindowTitle("Wybierz kraj")
        layout = QtWidgets.QVBoxLayout(dialog)

        listWidget = QtWidgets.QListWidget()
        for code, name in matches:
            item = QtWidgets.QListWidgetItem(f"{code} - {name}")
            item.setData(QtCore.Qt.ItemDataRole.UserRole, code)
            listWidget.addItem(item)
        layout.addWidget(listWidget)

        btns = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.StandardButton.Ok | QtWidgets.QDialogButtonBox.StandardButton.Cancel
        )
        layout.addWidget(btns)

        def onOk():
            selected = listWidget.currentItem()
            if selected:
                self.selectCountryByCode(selected.data(QtCore.Qt.ItemDataRole.UserRole))
            dialog.accept()

        def onCancel():
            dialog.reject()

        btns.accepted.connect(onOk)
        btns.rejected.connect(onCancel)

        dialog.exec()

    def selectCountryByCode(self, code):
        code = code.upper()
        for i in range(self.listCountries.count()):
            it = self.listCountries.item(i)
            if it.data(QtCore.Qt.ItemDataRole.UserRole) == code:
                self.listCountries.setCurrentItem(it)
                self.onCountrySelected(it)
                return
        QtWidgets.QMessageBox.information(self, "Informacja", "Kraj nie jest na liście.")

    def onCountrySelected(self, item):
        code = item.data(QtCore.Qt.ItemDataRole.UserRole)
        data = self.countries.get(code, {})

        self.lblName.setText(data.get("name", ""))
        self.lblCode.setText(code)
        self.lblCapital.setText(data.get("capital", ""))
        self.lblRegion.setText(data.get("region", ""))
        self.lblSubregion.setText(data.get("subregion", ""))
        self.lblPopulation.setText(str(data.get("population", "")))

        lat = data.get("lat")
        lon = data.get("lon")
        if lat is None or lon is None:
            latlng = data.get("latlng", [])
            if len(latlng) == 2:
                lat, lon = latlng
        self.lblLat.setText(str(lat) if lat is not None else "-")
        self.lblLon.setText(str(lon) if lon is not None else "-")

        domains = data.get("domains", [])
        if not domains:
            domains = data.get("tld", [])
        if isinstance(domains, str):
            domains = [domains]
        self.listDomains.clear()
        self.listDomains.addItems(domains)

        currencies = data.get("currencies", [])
        if isinstance(currencies, dict):
            currencies = list(currencies.keys())
        elif isinstance(currencies, str):
            currencies = [currencies]
        self.listCurrency.clear()
        self.listCurrency.addItems(currencies)

        self.loadFlagImage(code)

    def loadFlagImage(self, code):
        png_path = os.path.join(FLAGS_DIR, f"{code}.png")
        svg_path = os.path.join(FLAGS_DIR, f"{code}.svg")

        if not os.path.exists(png_path) and not os.path.exists(svg_path):
            try:
                r = requests.get(f"{API_URL}/countries/{code}/flag", timeout=10)
                r.raise_for_status()
                ext = ".svg" if b"<svg" in r.content.lower() else ".png"
                path = os.path.join(FLAGS_DIR, f"{code}{ext}")
                with open(path, "wb") as f:
                    f.write(r.content)
            except Exception:
                return

        if os.path.exists(png_path):
            pixmap = QtGui.QPixmap(png_path)
            self.lblFlag.setPixmap(pixmap)
        elif os.path.exists(svg_path):
            image = QtGui.QImage(220, 120, QtGui.QImage.Format.Format_ARGB32)
            image.fill(0x00000000)
            painter = QtGui.QPainter(image)
            painter.end()
            pixmap = QtGui.QPixmap.fromImage(image)
            self.lblFlag.setPixmap(pixmap)
