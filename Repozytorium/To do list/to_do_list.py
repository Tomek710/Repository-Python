import sys
import json
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QListWidget, QListWidgetItem, QInputDialog, QMessageBox
)
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt


class ToDoApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("📝 To-Do Lista")
        self.setGeometry(200, 200, 400, 500)
        self.setStyleSheet("background-color: #f5f5f5;")

        self.tasks = []
        self.file_name = "tasks.json"

        layout = QVBoxLayout()

        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("""
            QListWidget {
                background-color: #ffffff;
                border-radius: 8px;
                padding: 6px;
                font-size: 16px;
            }
            QListWidget::item {
                padding: 6px;
            }
        """)
        self.list_widget.itemChanged.connect(self.handle_check_toggle)
        layout.addWidget(self.list_widget)

        btn_layout = QHBoxLayout()

        add_btn = QPushButton("➕ Dodaj")
        add_btn.clicked.connect(self.add_task)
        add_btn.setStyleSheet(self.button_style("#4CAF50"))

        edit_btn = QPushButton("✏️ Edytuj")
        edit_btn.clicked.connect(self.edit_task)
        edit_btn.setStyleSheet(self.button_style("#2196F3"))

        delete_btn = QPushButton("🗑 Usuń")
        delete_btn.clicked.connect(self.delete_task)
        delete_btn.setStyleSheet(self.button_style("#f44336"))

        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(edit_btn)
        btn_layout.addWidget(delete_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

        self.load_tasks()

    # --- Styl przycisków ---
    def button_style(self, color):
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: {self.darken_color(color, 0.8)};
            }}
        """

    def darken_color(self, hex_color, factor):
        c = QColor(hex_color)
        r, g, b = [int(x * factor) for x in (c.red(), c.green(), c.blue())]
        return f"rgb({r},{g},{b})"

    # --- Funkcje główne ---
    def add_task(self):
        text, ok = QInputDialog.getText(self, "Dodaj zadanie", "Treść zadania:")
        if ok and text.strip():
            self.tasks.append({"text": text.strip(), "done": False})
            self.update_list()
            self.save_tasks()

    def edit_task(self):
        current_item = self.list_widget.currentItem()
        if not current_item:
            QMessageBox.warning(self, "Błąd", "Najpierw wybierz zadanie do edycji.")
            return

        index = self.list_widget.currentRow()
        text, ok = QInputDialog.getText(self, "Edytuj zadanie", "Nowa treść:", text=self.tasks[index]["text"])
        if ok and text.strip():
            self.tasks[index]["text"] = text.strip()
            self.update_list()
            self.save_tasks()

    def delete_task(self):
        index = self.list_widget.currentRow()
        if index < 0:
            QMessageBox.warning(self, "Błąd", "Najpierw wybierz zadanie do usunięcia.")
            return

        del self.tasks[index]
        self.update_list()
        self.save_tasks()

    # --- Obsługa checkboxów ---
    def handle_check_toggle(self, item):
        index = self.list_widget.row(item)
        if 0 <= index < len(self.tasks):
            self.tasks[index]["done"] = item.checkState() == Qt.CheckState.Checked
            self.update_task_style(item, self.tasks[index]["done"])
            self.save_tasks()

    # --- Aktualizacja wyglądu listy ---
    def update_list(self):
        self.list_widget.blockSignals(True)
        self.list_widget.clear()
        for task in self.tasks:
            item = QListWidgetItem(task["text"])
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEditable)
            item.setCheckState(Qt.CheckState.Checked if task["done"] else Qt.CheckState.Unchecked)
            self.update_task_style(item, task["done"])
            self.list_widget.addItem(item)
        self.list_widget.blockSignals(False)

    def update_task_style(self, item, done):
        font = QFont("Arial", 14)
        if done:
            item.setForeground(QColor("#757575"))  # Szary kolor
            font.setStrikeOut(True)                # Przekreślenie
            font.setBold(True)
        else:
            item.setForeground(QColor("#212121"))  # Normalny
            font.setStrikeOut(False)
            font.setBold(False)
        item.setFont(font)

    # --- Zapis / odczyt ---
    def save_tasks(self):
        with open(self.file_name, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=4)

    def load_tasks(self):
        try:
            with open(self.file_name, "r", encoding="utf-8") as f:
                self.tasks = json.load(f)
                self.update_list()
        except FileNotFoundError:
            self.tasks = []


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ToDoApp()
    window.show()
    sys.exit(app.exec())
