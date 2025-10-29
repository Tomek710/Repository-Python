import sys
import re
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel,
    QLineEdit, QPushButton, QComboBox, QMessageBox,
    QFileDialog, QTextEdit, QHBoxLayout
)
from PyQt6.QtCore import Qt


def split_identifier(name: str):
    """Rozdziela nazwę na listę słów niezależnie od stylu."""
    if "-" in name:
        parts = name.split("-")
    elif "_" in name:
        parts = name.split("_")
    else:
        parts = re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])", name)
    return [p.lower() for p in parts if p]


def convert_style(name: str, target_style: str) -> str:
    """Konwertuje nazwę zmiennej na określony styl."""
    parts = split_identifier(name)
    if not parts:
        return name

    if target_style == "snake_case":
        return "_".join(parts)
    elif target_style == "camelCase":
        return parts[0] + "".join(word.capitalize() for word in parts[1:])
    elif target_style == "PascalCase":
        return "".join(word.capitalize() for word in parts)
    elif target_style == "SCREAMING_SNAKE_CASE":
        return "_".join(parts).upper()
    elif target_style == "kebab-case":
        return "-".join(parts)
    else:
        return name


def convert_text_variables(text: str, target_style: str) -> str:
    """Znajduje i konwertuje wszystkie identyfikatory zmiennych w tekście."""
    pattern = r'\b[a-zA-Z_][a-zA-Z0-9_-]*\b'

    def repl(match):
        word = match.group(0)
        # Nie zmieniamy słów kluczowych, liczb ani bardzo krótkich nazw
        if word in {"if", "for", "while", "class", "def", "return", "import", "from", "and", "or", "not", "True", "False", "None"}:
            return word
        return convert_style(word, target_style)

    return re.sub(pattern, repl, text)


class StyleConverter(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Konwerter stylów zapisu zmiennych – PyQt6")
        self.setMinimumSize(600, 500)

        self.file_path = None

        layout = QVBoxLayout()

        # --- Wczytywanie pliku ---
        file_layout = QHBoxLayout()
        self.file_label = QLabel("Nie wybrano pliku")
        self.open_button = QPushButton("📂 Wybierz plik")
        self.open_button.clicked.connect(self.open_file)
        file_layout.addWidget(self.file_label)
        file_layout.addWidget(self.open_button)
        layout.addLayout(file_layout)

        # --- Pole wejściowe ---
        self.label_input = QLabel("Lub wpisz pojedynczą nazwę zmiennej:")
        layout.addWidget(self.label_input)

        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("np. userName, user_name, UserName...")
        layout.addWidget(self.input_field)

        # --- Styl docelowy ---
        self.label_target = QLabel("Wybierz styl docelowy:")
        layout.addWidget(self.label_target)

        self.style_box = QComboBox()
        self.style_box.addItems([
            "snake_case",
            "camelCase",
            "PascalCase",
            "SCREAMING_SNAKE_CASE",
            "kebab-case"
        ])
        layout.addWidget(self.style_box)

        # --- Wynik ---
        self.result_label = QLabel("Wynik:")
        layout.addWidget(self.result_label)

        self.result_field = QLineEdit()
        self.result_field.setReadOnly(True)
        layout.addWidget(self.result_field)

        # --- Przycisk konwersji ---
        button_layout = QHBoxLayout()
        self.convert_button = QPushButton("🔁 Konwertuj")
        self.convert_button.clicked.connect(self.convert)
        self.save_button = QPushButton("💾 Zapisz jako...")
        self.save_button.clicked.connect(self.save_file)
        button_layout.addWidget(self.convert_button)
        button_layout.addWidget(self.save_button)
        layout.addLayout(button_layout)

        # --- Podgląd tekstu ---
        self.text_area = QTextEdit()
        self.text_area.setPlaceholderText("Tu pojawi się zawartość pliku lub wynik konwersji...")
        layout.addWidget(self.text_area)

        self.setLayout(layout)

    # ====== Funkcje GUI ======
    def open_file(self):
        """Wybór pliku i wczytanie treści."""
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Wybierz plik", "", "Pliki tekstowe (*.py *.js *.txt *.cpp *.java);;Wszystkie pliki (*)"
        )
        if file_name:
            self.file_path = file_name
            self.file_label.setText(Path(file_name).name)
            with open(file_name, "r", encoding="utf-8") as f:
                content = f.read()
                self.text_area.setText(content)

    def convert(self):
        """Konwertuje pojedyncze słowo lub cały tekst z pliku."""
        target = self.style_box.currentText()
        text_input = self.input_field.text().strip()
        text_content = self.text_area.toPlainText().strip()

        if text_input:
            result = convert_style(text_input, target)
            self.result_field.setText(result)
        elif text_content:
            converted = convert_text_variables(text_content, target)
            self.text_area.setText(converted)
            QMessageBox.information(self, "Sukces", "Zawartość pliku została przekonwertowana.")
        else:
            QMessageBox.warning(self, "Błąd", "Podaj nazwę lub wczytaj plik.")

    def save_file(self):
        """Zapisuje wynik konwersji do nowego pliku."""
        if not self.text_area.toPlainText().strip():
            QMessageBox.warning(self, "Błąd", "Brak danych do zapisania.")
            return

        file_name, _ = QFileDialog.getSaveFileName(
            self, "Zapisz plik jako", "converted.txt", "Pliki tekstowe (*.txt *.py *.js)"
        )
        if file_name:
            with open(file_name, "w", encoding="utf-8") as f:
                f.write(self.text_area.toPlainText())
            QMessageBox.information(self, "Zapisano", f"Plik zapisano jako:\n{file_name}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = StyleConverter()
    window.show()
    sys.exit(app.exec())
