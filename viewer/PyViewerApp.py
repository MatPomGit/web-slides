import sys
import os
import subprocess
import importlib

# --- AUTOMATYCZNY INSTALATOR BIBLIOTEK ---
REQUIRED_PACKAGES = {
    "PySide6": "PySide6",
    "pymupdf": "pymupdf",
    "pymupdf4llm": "pymupdf4llm",
    "pytesseract": "pytesseract",
    "pptx": "python-pptx",
    "PIL": "Pillow"
}

def auto_install_dependencies():
    print("Weryfikacja bibliotek systemowych...")
    for module_name, pip_name in REQUIRED_PACKAGES.items():
        try:
            importlib.import_module(module_name)
        except ImportError:
            print(f"Brakująca biblioteka: '{pip_name}'. Rozpoczynam automatyczną instalację...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])
                print(f"Pomyślnie zainstalowano: {pip_name}")
            except Exception as e:
                print(f"Krytyczny błąd instalacji pakietu {pip_name}: {e}")
                sys.exit(1)

auto_install_dependencies()

# --- WŁAŚCIWE IMPORTY ---
import shutil
import pymupdf  
import pymupdf4llm
import pytesseract
from pptx import Presentation

from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QFileDialog, QLabel, 
                             QScrollArea, QStatusBar, QTextEdit, QSplitter, 
                             QMessageBox, QDialog, QMenuBar)
from PySide6.QtGui import QPixmap, QImage, QKeyEvent, QWheelEvent, QAction
from PySide6.QtCore import Qt, QEvent, QTimer, QTime


class PresentationTimerWidget(QWidget):
    """Pływający widżet stopera dla trybu pełnoekranowego (prezentacji)"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("""
            PresentationTimerWidget {
                background-color: rgba(30, 30, 30, 180);
                border-radius: 8px;
            }
            QLabel {
                color: #ffffff;
                font-family: 'Segoe UI', Arial, sans-serif;
                font-size: 20px;
                font-weight: bold;
                background: transparent;
            }
            QPushButton {
                background-color: #d32f2f;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 2px 8px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #f44336;
            }
        """)
        
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(12, 6, 12, 6)
        self.layout.setSpacing(10)
        
        self.lbl_time = QLabel("00:00")
        self.layout.addWidget(self.lbl_time)
        
        self.btn_reset = QPushButton("Reset")
        self.btn_reset.clicked.connect(self.reset_timer)
        self.btn_reset.hide()
        self.layout.addWidget(self.btn_reset)
        
        self.current_time = QTime(0, 0, 0)
        
    def set_time(self, qtime_obj):
        self.current_time = qtime_obj
        self.lbl_time.setText(self.current_time.toString("mm:ss"))
        
    def reset_timer(self):
        if self.parentWidget() and hasattr(self.parentWidget(), 'global_reset_timer'):
            self.parentWidget().global_reset_timer()
        
    def enterEvent(self, event):
        self.btn_reset.show()
        self.adjustSize()
        super().enterEvent(event)
        
    def leaveEvent(self, event):
        self.btn_reset.hide()
        self.adjustSize()
        super().leaveEvent(event)


class FooterTimerWidget(QWidget):
    """Miniaturowy widżet stopera wbudowany w stopkę (pasek statusu) okna głównego"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QLabel {
                color: #555555;
                font-family: monospace;
                font-size: 10px;
                background: transparent;
            }
            QPushButton {
                background-color: #777777;
                color: white;
                border: none;
                border-radius: 2px;
                padding: 1px 4px;
                font-size: 9px;
            }
            QPushButton:hover {
                background-color: #d32f2f;
            }
        """)
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(5, 0, 5, 0)
        self.layout.setSpacing(4)
        
        self.lbl_time = QLabel("Czas: 00:00")
        self.layout.addWidget(self.lbl_time)
        
        self.btn_reset = QPushButton("Reset")
        self.btn_reset.clicked.connect(self.reset_timer)
        self.btn_reset.hide()
        self.layout.addWidget(self.btn_reset)
        
    def set_time(self, qtime_obj):
        self.lbl_time.setText(f"Czas: {qtime_obj.toString('mm:ss')}")
        
    def reset_timer(self):
        if self.window() and hasattr(self.window(), 'global_reset_timer'):
            self.window().global_reset_timer()
            
    def enterEvent(self, event):
        self.btn_reset.show()
        super().enterEvent(event)
        
    def leaveEvent(self, event):
        self.btn_reset.hide()
        super().leaveEvent(event)


class TextDisplayDialog(QDialog):
    def __init__(self, title, text, default_extension=".txt", parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(700, 600)
        self.extracted_text = text
        self.default_ext = default_extension
        
        layout = QVBoxLayout(self)
        self.txt_display = QTextEdit()
        self.txt_display.setText(text)
        self.txt_display.setReadOnly(True)
        self.txt_display.setStyleSheet("font-family: 'Consolas', 'Courier New', monospace; font-size: 12px;")
        layout.addWidget(self.txt_display)
        
        button_layout = QHBoxLayout()
        btn_save = QPushButton("💾 Zapisz jako plik...")
        btn_save.clicked.connect(self.save_to_file)
        button_layout.addWidget(btn_save)
        
        btn_close = QPushButton("Zamknij")
        btn_close.clicked.connect(self.accept)
        button_layout.addWidget(btn_close)
        layout.addLayout(button_layout)

    def save_to_file(self):
        filter_str = "Pliki Markdown (*.md)" if self.default_ext == ".md" else "Pliki Tekstowe (*.txt)"
        save_path, _ = QFileDialog.getSaveFileName(
            self, "Zapisz wynik analizy AI", f"analiza_ai{self.default_ext}", f"{filter_str};;Wszystkie pliki (*)"
        )
        if save_path:
            try:
                with open(save_path, "w", encoding="utf-8") as file:
                    file.write(self.extracted_text)
                QMessageBox.information(self, "Sukces", f"Pomyślnie zapisano plik:\n{save_path}")
            except Exception as e:
                QMessageBox.critical(self, "Błąd zapisu", str(e))


class ClickableLabel(QLabel):
    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self.parent_app = parent

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton and self.parent_app:
            self.parent_app.toggle_presentation_mode()

    def wheelEvent(self, event: QWheelEvent):
        if event.modifiers() == Qt.ControlModifier and self.parent_app:
            angle = event.angleDelta().y()
            if angle > 0:
                self.parent_app.zoom_in()
            elif angle < 0:
                self.parent_app.zoom_out()
            event.accept()
        else:
            super().wheelEvent(event)


class DocViewerApp(QMainWindow):
    APP_NAME = "PyViewerApp"
    APP_VERSION = "v1.2.0"

    def __init__(self):
        super().__init__()
        # NOWOŚĆ: Ustawienie nowej nazwy programu oraz wersji w nagłówku
        self.setWindowTitle(f"{self.APP_NAME} - {self.APP_VERSION}")
        self.setGeometry(100, 100, 1100, 850)

        # Stan aplikacji
        self.pdf_doc = None
        self.current_pdf_path = None
        self.original_opened_path = None 
        self.current_page = 0
        self.slide_notes = {}
        self.is_presentation_mode = False
        
        self.zoom_level = 1.0 
        self.auto_fit_mode = True  
        self.current_pixmap_image = None

        # Zmienne licznika czasu
        self.global_time = QTime(0, 0, 0)
        self.master_timer = QTimer(self)
        self.master_timer.timeout.connect(self.global_timer_tick)

        self.init_ui()
        QApplication.instance().installEventFilter(self)
        self.master_timer.start(1000)

    def init_ui(self):
        self.menu_bar = QMenuBar(self)
        self.setMenuBar(self.menu_bar)

        # Menu Plik
        file_menu = self.menu_bar.addMenu("Plik")
        act_open = QAction("Otwórz plik (PDF/PPTX)", self)
        act_open.triggered.connect(self.open_file)
        file_menu.addAction(act_open)
        
        self.act_save = QAction("Zapisz bieżący render jako PDF...", self)
        self.act_save.triggered.connect(self.save_as_pdf)
        self.act_save.setEnabled(False)
        file_menu.addAction(self.act_save)
        
        self.act_save_copy = QAction("Zapisz kopię pliku jako...", self)
        self.act_save_copy.triggered.connect(self.save_file_copy)
        self.act_save_copy.setEnabled(False)
        file_menu.addAction(self.act_save_copy)
        
        file_menu.addSeparator()
        act_exit = QAction("Zakończ", self)
        act_exit.triggered.connect(self.close)
        file_menu.addAction(act_exit)

        # Menu Widok
        view_menu = self.menu_bar.addMenu("Widok")
        self.act_pres = QAction("Tryb prezentacji (F5 / Double Click)", self)
        self.act_pres.triggered.connect(self.toggle_presentation_mode)
        self.act_pres.setEnabled(False)
        view_menu.addAction(self.act_pres)
        
        self.act_toggle_notes = QAction("Pokaż/Ukryj notatki (N)", self)
        self.act_toggle_notes.triggered.connect(self.toggle_notes_visibility)
        view_menu.addAction(self.act_toggle_notes)
        
        view_menu.addSeparator()
        
        self.act_auto_fit = QAction("Dopasuj do okna (Z / F)", self)
        self.act_auto_fit.triggered.connect(self.reset_to_auto_fit)
        self.act_auto_fit.setEnabled(False)
        view_menu.addAction(self.act_auto_fit)
        
        act_zoom_in = QAction("Przybliż widok (Ctrl + Kółko w górę)", self)
        act_zoom_in.triggered.connect(self.zoom_in)
        view_menu.addAction(act_zoom_in)
        
        act_zoom_out = QAction("Oddal widok (Ctrl + Kółko w dół)", self)
        act_zoom_out.triggered.connect(self.zoom_out)
        view_menu.addAction(act_zoom_out)

        # Menu Więcej
        more_menu = self.menu_bar.addMenu("Więcej")
        self.act_attach = QAction("📎 Dodaj załącznik do bieżącej strony...", self)
        self.act_attach.triggered.connect(self.add_attachment_to_page)
        self.act_attach.setEnabled(False)
        more_menu.addAction(self.act_attach)
        more_menu.addSeparator()
        
        self.act_ocr = QAction("Rozpoznaj tekst OCR z tego slajdu", self)
        self.act_ocr.triggered.connect(self.run_ocr_on_slide)
        self.act_ocr.setEnabled(False)
        more_menu.addAction(self.act_ocr)
        
        more_menu.addSeparator()
        self.act_to_markdown = QAction("Eksportuj cały dokument do Markdown (.md)", self)
        self.act_to_markdown.triggered.connect(self.convert_to_markdown)
        self.act_to_markdown.setEnabled(False)
        more_menu.addAction(self.act_to_markdown)
        
        self.act_extract_text_llm = QAction("Wyciągnij czysty tekst (.txt)", self)
        self.act_extract_text_llm.triggered.connect(self.extract_text_via_llm)
        self.act_extract_text_llm.setEnabled(False)
        more_menu.addAction(self.act_extract_text_llm)

        # Struktura Centralna GUI
        self.main_widget = QWidget()
        self.setCentralWidget(self.main_widget)
        self.main_layout = QVBoxLayout(self.main_widget)
        self.main_layout.setContentsMargins(10, 5, 10, 10)

        # Dolna nawigacja
        self.navigation_panel = QWidget()
        nav_layout = QHBoxLayout(self.navigation_panel)
        nav_layout.setContentsMargins(0, 0, 0, 5)
        
        self.btn_prev = QPushButton("◀ Poprzedni slajd (←)")
        self.btn_prev.clicked.connect(self.prev_page)
        self.btn_prev.setEnabled(False)
        nav_layout.addWidget(self.btn_prev)

        self.btn_auto_fit = QPushButton("📐 Automatyczne dopasowanie (Z / F)")
        self.btn_auto_fit.clicked.connect(self.reset_to_auto_fit)
        self.btn_auto_fit.setEnabled(False)
        nav_layout.addWidget(self.btn_auto_fit)

        self.btn_next = QPushButton("Następny slajd (→ / Spacja) ▶")
        self.btn_next.clicked.connect(self.next_page)
        self.btn_next.setEnabled(False)
        nav_layout.addWidget(self.btn_next)

        self.main_layout.addWidget(self.navigation_panel)

        # Splitter slajd/notatki
        self.splitter = QSplitter(Qt.Vertical)
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setAlignment(Qt.AlignCenter)
        
        self.page_label = ClickableLabel(f"Witaj w {self.APP_NAME}. Przejdź do 'Plik' -> 'Otwórz plik', aby rozpocząć.", self)
        self.page_label.setAlignment(Qt.AlignCenter)
        self.scroll_area.setWidget(self.page_label)
        self.splitter.addWidget(self.scroll_area)

        # Panel Notatek
        self.notes_container = QWidget()
        notes_layout = QVBoxLayout(self.notes_container)
        notes_layout.setContentsMargins(0, 5, 0, 0)
        
        notes_title = QLabel("Notatki prelegenta:")
        notes_title.setStyleSheet("font-weight: bold; color: #444;")
        notes_layout.addWidget(notes_title)
        
        self.txt_notes = QTextEdit()
        self.txt_notes.setReadOnly(True)
        self.txt_notes.setPlaceholderText("Brak notatek dla tego slajdu.")
        self.txt_notes.setStyleSheet("background-color: #fcfcfc; font-size: 13px; color: #222;")
        notes_layout.addWidget(self.txt_notes)
        
        self.splitter.addWidget(self.notes_container)
        self.splitter.setSizes([600, 150])
        self.main_layout.addWidget(self.splitter)

        self.presentation_timer = PresentationTimerWidget(self)
        self.presentation_timer.hide()

        # Stopka okna programu
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self.footer_timer = FooterTimerWidget(self)
        self.status_bar.addPermanentWidget(self.footer_timer)

    def global_timer_tick(self):
        self.global_time = self.global_time.addSecs(1)
        self.footer_timer.set_time(self.global_time)
        self.presentation_timer.set_time(self.global_time)

    def global_reset_timer(self):
        self.global_time = QTime(0, 0, 0)
        self.footer_timer.set_time(self.global_time)
        self.presentation_timer.set_time(self.global_time)

    def eventFilter(self, obj, event):
        if event.type() == QEvent.KeyPress:
            key_event = QKeyEvent(event)
            if key_event.key() in (Qt.Key_Z, Qt.Key_F):
                if not self.txt_notes.hasFocus() and self.pdf_doc:
                    self.reset_to_auto_fit()
                    return True
            if key_event.key() == Qt.Key_Right:
                self.next_page()
                return True
            elif key_event.key() == Qt.Key_Left:
                self.prev_page()
                return True
            elif key_event.key() in (Qt.Key_F5, Qt.Key_F11):
                self.toggle_presentation_mode()
                return True
            elif key_event.key() == Qt.Key_Escape and self.is_presentation_mode:
                self.toggle_presentation_mode()
                return True
            elif key_event.key() == Qt.Key_N and not self.is_presentation_mode:
                self.toggle_notes_visibility()
                return True
            elif key_event.key() == Qt.Key_Space:
                self.next_page()
                return True
        return super().eventFilter(obj, event)

    def reset_to_auto_fit(self):
        self.auto_fit_mode = True
        self.zoom_level = 1.0
        self.show_page()
        self.status_bar.showMessage("Włączono automatyczne dopasowanie widoku.", 2000)

    def add_attachment_to_page(self):
        if not self.pdf_doc:
            return
        file_path, _ = QFileDialog.getOpenFileName(self, "Wybierz plik do załączenia", "", "Wszystkie pliki (*)")
        if not file_path:
            return
        file_name = os.path.basename(file_path)
        self.status_bar.showMessage(f"Trwa dodawanie załącznika: {file_name}...")
        QApplication.processEvents()
        try:
            with open(file_path, "rb") as f:
                attachment_data = f.read()
            page = self.pdf_doc[self.current_page]
            point = pymupdf.Point(50, 50)
            page.add_file_annot(point, attachment_data, file_name)
            self.show_page()
            QMessageBox.information(self, "Załącznik dodany", f"Plik '{file_name}' został osadzony na stronie {self.current_page + 1}.")
        except Exception as e:
            QMessageBox.critical(self, "Błąd", str(e))

    def run_ocr_on_slide(self):
        if self.current_pixmap_image is None:
            return
        self.status_bar.showMessage("Trwa analiza graficzna OCR...")
        QApplication.processEvents()
        try:
            buffer = self.current_pixmap_image.convertToFormat(QImage.Format_RGB888)
            width, height = buffer.width(), buffer.height()
            ptr = buffer.bits()
            from PIL import Image
            pil_img = Image.frombytes("RGB", (width, height), ptr.asstring())
            extracted_text = pytesseract.image_to_string(pil_img, lang="pol+eng").strip()
            if not extracted_text:
                extracted_text = "Metoda OCR nie wykryła żadnego tekstu."
            dialog = TextDisplayDialog(f"Skanowanie OCR - Strona {self.current_page + 1}", extracted_text, ".txt", self)
            dialog.exec()
        except Exception as e:
            QMessageBox.critical(self, "Błąd OCR", str(e))

    def convert_to_markdown(self):
        if not self.current_pdf_path:
            return
        try:
            md_text = pymupdf4llm.to_markdown(self.current_pdf_path)
            dialog = TextDisplayDialog("Dokument jako Markdown (.md)", md_text, ".md", self)
            dialog.exec()
        except Exception as e:
            QMessageBox.critical(self, "Błąd eksportu", str(e))

    def extract_text_via_llm(self):
        if not self.current_pdf_path:
            return
        try:
            md_text = pymupdf4llm.to_markdown(self.current_pdf_path, show_images=False)
            dialog = TextDisplayDialog("Wyciągnięty tekst strukturalny (.txt)", md_text, ".txt", self)
            dialog.exec()
        except Exception as e:
            QMessageBox.critical(self, "Błąd", str(e))

    def toggle_notes_visibility(self):
        if self.notes_container.isVisible():
            self.notes_container.hide()
        else:
            self.notes_container.show()
            self.splitter.setSizes([self.height() - 200, 150])
        if not self.is_presentation_mode:
            self.show_page()

    def zoom_in(self):
        self.auto_fit_mode = False
        if self.zoom_level < 4.0:
            self.zoom_level += 0.15
            self.show_page()

    def zoom_out(self):
        self.auto_fit_mode = False
        if self.zoom_level > 0.3:
            self.zoom_level -= 0.15
            self.show_page()

    def toggle_presentation_mode(self):
        if not self.pdf_doc:
            return

        if not self.is_presentation_mode:
            self.is_presentation_mode = True
            self.menu_bar.hide()
            self.navigation_panel.hide()
            self.notes_container.hide()
            self.status_bar.hide()
            self.main_widget.setStyleSheet("background-color: black;")
            self.scroll_area.setStyleSheet("background-color: black; border: none;")
            self.main_layout.setContentsMargins(0, 0, 0, 0)
            self.showFullScreen()
            self.reposition_timer()
            self.presentation_timer.show()
        else:
            self.is_presentation_mode = False
            self.presentation_timer.hide() 
            self.menu_bar.show()
            self.navigation_panel.show()
            self.notes_container.show()
            self.status_bar.show()
            self.main_widget.setStyleSheet("")
            self.scroll_area.setStyleSheet("")
            self.main_layout.setContentsMargins(10, 5, 10, 10)
            self.showNormal()
            
        self.show_page()

    def reposition_timer(self):
        if self.is_presentation_mode:
            self.presentation_timer.raise_()
            margin = 20
            widget_width = self.presentation_timer.width()
            self.presentation_timer.move(self.width() - widget_width - margin, margin)

    def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Otwórz plik", "", "Dokumenty (*.pdf *.pptx)")
        if not file_path:
            return

        self.status_bar.showMessage("Przetwarzanie dokumentu...")
        QApplication.processEvents()

        self.slide_notes.clear()
        self.current_page = 0
        self.zoom_level = 1.0
        self.auto_fit_mode = True  
        self.original_opened_path = file_path 
        pdf_to_open = file_path

        if file_path.endswith('.pptx'):
            try:
                prs = Presentation(file_path)
                for i, slide in enumerate(prs.slides):
                    if slide.has_notes_slide and slide.notes_slide.notes_text_frame:
                        notes_text = slide.notes_slide.notes_text_frame.text.strip()
                        if notes_text:
                            self.slide_notes[i] = notes_text
            except Exception as e:
                print(f"Błąd parsera PPTX: {e}")

            pdf_fallback = file_path.replace('.pptx', '.pdf')
            if os.path.exists(pdf_fallback):
                pdf_to_open = pdf_fallback
            else:
                self.status_bar.showMessage("Brak powiązanego pliku PDF dla tego pliku PPTX.", 6000)
                return

        try:
            self.pdf_doc = pymupdf.open(pdf_to_open)
            self.current_pdf_path = pdf_to_open
            self.show_page()
            
            self.btn_prev.setEnabled(True)
            self.btn_next.setEnabled(True)
            self.btn_auto_fit.setEnabled(True)
            self.act_save.setEnabled(True)
            self.act_save_copy.setEnabled(True) 
            self.act_pres.setEnabled(True)
            self.act_auto_fit.setEnabled(True)
            self.act_ocr.setEnabled(True)
            self.act_to_markdown.setEnabled(True)
            self.act_extract_text_llm.setEnabled(True)
            self.act_attach.setEnabled(True)
            
            self.status_bar.showMessage("Plik załadowany pomyślnie.", 3000)
        except Exception as e:
            self.status_bar.showMessage(f"Błąd ładowania: {str(e)}", 5000)

    def save_as_pdf(self):
        if not self.pdf_doc:
            return
        suggested_name = os.path.basename(self.current_pdf_path)
        save_path, _ = QFileDialog.getSaveFileName(self, "Zapisz jako plik PDF", suggested_name, "Pliki PDF (*.pdf)")
        if save_path:
            try:
                self.pdf_doc.save(save_path)
                QMessageBox.information(self, "Sukces", f"Zapisano plik PDF:\n{save_path}")
            except Exception as e:
                QMessageBox.critical(self, "Błąd zapisu", str(e))

    def save_file_copy(self):
        if not self.original_opened_path:
            return
        suggested_name = os.path.basename(self.original_opened_path)
        _, ext = os.path.splitext(suggested_name)
        ext_upper = ext.upper()[1:]
        save_path, _ = QFileDialog.getSaveFileName(self, f"Zapisz kopię pliku {ext_upper}", suggested_name, f"Pliki {ext_upper} (*{ext})")
        if save_path:
            try:
                shutil.copy(self.original_opened_path, save_path)
                QMessageBox.information(self, "Kopia zapisana", f"Utworzono kopię pliku:\n{save_path}")
            except Exception as e:
                QMessageBox.critical(self, "Błąd", str(e))

    def show_page(self):
        """UAKTUALNIONY MECHANIZM: Bezstratne generowanie grafiki w wysokiej rozdzielczości (HD/4K)"""
        if not self.pdf_doc:
            return

        page = self.pdf_doc.load_page(self.current_page)
        
        # 1. Określamy docelowy obszar rysowania w oknie programu
        if self.is_presentation_mode:
            target_size = QApplication.primaryScreen().size()
        else:
            target_size = self.scroll_area.size() * 0.96

        # 2. Pobieramy natywne proporcje oryginalnej strony wektorowej PDF
        rect = page.rect
        pdf_width = rect.width
        pdf_height = rect.height

        # 3. Wyliczamy idealny współczynnik skalowania, dopasowany do geometrii ekranu użytkownika
        scale_w = target_size.width() / pdf_width
        scale_h = target_size.height() / pdf_height
        fit_scale = min(scale_w, scale_h)

        # Uwzględniamy aktualny poziom przybliżenia (Zoom) użytkownika
        if not self.auto_fit_mode or self.is_presentation_mode:
            fit_scale *= self.zoom_level

        # Zapobiegamy mikroskopijnym wartościom
        if fit_scale <= 0:
            fit_scale = 1.0

        # 4. ZALETA HD: Renderujemy plik bezpośrednio do wyliczonej rozdzielczości pikselowej
        # Eliminujemy rozmycie powodowane uprzednim skalowaniem małych grafik przez QPixmap
        mat = pymupdf.Matrix(fit_scale, fit_scale)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        
        # Konwersja surowej matrycy kolorów PyMuPDF do natywnego formatu PySide QImage
        self.current_pixmap_image = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(self.current_pixmap_image)

        # Wyświetlamy slajd
        self.page_label.setPixmap(pixmap)
        
        # Aktualizacja notatek
        current_note = self.slide_notes.get(self.current_page, "Brak notatek dla tego slajdu.")
        self.txt_notes.setText(current_note)
        
        # NOWOŚĆ: Wyświetlanie aktualnej wersji programu oraz parametrów w stopce (Status Bar)
        version_prefix = f" [{self.APP_NAME} {self.APP_VERSION}] | "
        if self.auto_fit_mode:
            self.status_bar.showMessage(f"{version_prefix}Slajd {self.current_page + 1} z {len(self.pdf_doc)} | Dopasowanie automatyczne")
        else:
            zoom_pct = int(self.zoom_level * 100)
            self.status_bar.showMessage(f"{version_prefix}Slajd {self.current_page + 1} z {len(self.pdf_doc)} | Skala: {zoom_pct}%")

    def prev_page(self):
        if self.pdf_doc and self.current_page > 0:
            self.current_page -= 1
            self.show_page()

    def next_page(self):
        if self.pdf_doc and self.current_page < len(self.pdf_doc) - 1:
            self.current_page += 1
            self.show_page()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.pdf_doc and not self.is_presentation_mode:
            self.show_page()
        if self.is_presentation_mode:
            self.reposition_timer()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    viewer = DocViewerApp()
    viewer.show()
    sys.exit(app.exec())