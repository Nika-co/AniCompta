 (cd "$(git rev-parse --show-toplevel)" && git apply --3way <<'EOF' 
diff --git a/main.py b/main.py
index 59b7f7f67e4cb2fe19d60f133a3b8a163bad5a79..7ebf5827bdeb7397748c4220b4b38781b0c10451 100644
--- a/main.py
+++ b/main.py
@@ -1,203 +1,222 @@
 import sys
+import sqlite3
 from PyQt6.QtWidgets import (
     QApplication,
     QMainWindow,
     QWidget,
     QHBoxLayout,
     QVBoxLayout,
     QPushButton,
     QStackedWidget,
     QLabel,
     QStyle,
     QButtonGroup,
 )
 from PyQt6.QtGui import QFont, QIcon, QPalette, QColor
 from PyQt6.QtCore import Qt
 
 # On importe nos modules personnalisés
 from database import setup_database
 from ui_dashboard import DashboardPage
 from ui_clients import ClientsPage, ClientsListWidget
 from ui_devis import DevisPage
 from ui_factures import FacturesPage
 from ui_settings import SettingsPage
 from ui_catalogue import CataloguePage
+from ui_animaux import AnimalsPage
 
 STYLESHEET = """
     QWidget {
         font-family: Segoe UI;
-        font-size: 10pt;
+        font-size: 12pt;
         color: #f0f0f0;
     }
     #NavBar {
         background-color: #2b2b2b;
     }
     #AppName {
-        font-size: 16pt;
+        font-size: 18pt;
         font-weight: bold;
         color: #ffffff;
         padding-bottom: 10px;
     }
     #NavBar QPushButton {
         background-color: transparent;
         border: none;
         padding: 10px;
         text-align: left;
-        font-size: 11pt;
+        font-size: 13pt;
         color: #f0f0f0;
         border-radius: 5px;
     }
     #NavBar QPushButton:hover {
         background-color: #3d3d3d;
     }
     #NavBar QPushButton:checked {
         background-color: #0078d7;
         color: white;
     }
     QPushButton {
         background-color: #0078d7;
         color: white;
         border-radius: 4px;
         padding: 8px 12px;
-        font-size: 10pt;
+        font-size: 12pt;
         font-weight: bold;
     }
     QPushButton:hover {
         background-color: #005a9e;
     }
     QLabel[objectName="pageTitle"] {
-        font-size: 16pt;
+        font-size: 18pt;
         font-weight: bold;
         color: #ffffff;
         padding-bottom: 10px;
     }
     QHeaderView::section {
         background-color: #3d3d3d;
         padding: 4px;
         border: 1px solid #5d5d5d;
-        font-size: 10pt;
+        font-size: 12pt;
         font-weight: bold;
     }
     QTableView {
         background-color: #232323;
         alternate-background-color: #2d2d2d;
         gridline-color: #3d3d3d;
         selection-background-color: #0078d7;
     }
 """
 
 class MainWindow(QMainWindow):
     def __init__(self):
         super().__init__()
         self.setWindowTitle("AniCompta - Gestion Professionnelle")
         self.setGeometry(100, 100, 1200, 800)
         
         central_widget = QWidget()
         self.setCentralWidget(central_widget)
         main_layout = QHBoxLayout(central_widget)
 
         nav_bar = QWidget()
         nav_bar.setObjectName("NavBar")
         nav_bar.setFixedWidth(200)
         nav_layout = QVBoxLayout(nav_bar)
         
         app_title = QLabel("AniCompta")
         app_title.setObjectName("AppName")
         nav_layout.addWidget(app_title)
 
         self.pages_widget = QStackedWidget()
         
         self.factures_page = FacturesPage()
         self.devis_page = DevisPage(self.factures_page.load_factures)
         self.settings_page = SettingsPage()
         self.clients_page = ClientsPage()
+        self.animaux_page = AnimalsPage()
         self.dashboard_page = DashboardPage(self.switch_to_clients, self.switch_to_devis)
         self.catalogue_page = CataloguePage()
 
         self.pages_widget.addWidget(self.dashboard_page)
         self.pages_widget.addWidget(self.clients_page)
+        self.pages_widget.addWidget(self.animaux_page)
         self.pages_widget.addWidget(self.devis_page)
         self.pages_widget.addWidget(self.factures_page)
         self.pages_widget.addWidget(self.catalogue_page)
         self.pages_widget.addWidget(QLabel("Page Comptabilité (en construction)"))
         self.pages_widget.addWidget(self.settings_page)
 
         buttons_info = {
             "Tableau de Bord": 0,
             "Clients": 1,
-            "Devis": 2,
-            "Factures": 3,
-            "Catalogue": 4,
-            "Comptabilité": 5,
-            "Paramètres": 6,
+            "Animaux": 2,
+            "Devis": 3,
+            "Factures": 4,
+            "Catalogue": 5,
+            "Comptabilité": 6,
+            "Paramètres": 7,
         }
         icon_map = {
             "Tableau de Bord": QStyle.StandardPixmap.SP_ComputerIcon,
             "Clients": QStyle.StandardPixmap.SP_DirHomeIcon,
+            "Animaux": QStyle.StandardPixmap.SP_FileDialogListView,
             "Devis": QStyle.StandardPixmap.SP_FileIcon,
             "Factures": QStyle.StandardPixmap.SP_FileLinkIcon,
             "Catalogue": QStyle.StandardPixmap.SP_DirOpenIcon,
             "Comptabilité": QStyle.StandardPixmap.SP_FileDialogDetailedView,
             "Paramètres": QStyle.StandardPixmap.SP_MessageBoxInformation,
         }
         
         self.nav_buttons_group = QButtonGroup(self)
         for text, index in buttons_info.items():
             button = QPushButton(text)
             button.setMinimumHeight(40)
             button.setCheckable(True)
             icon = self.style().standardIcon(icon_map[text])
             button.setIcon(icon)
             button.clicked.connect(lambda checked, i=index: self.pages_widget.setCurrentIndex(i))
             self.nav_buttons_group.addButton(button)
             nav_layout.addWidget(button)
         
         self.nav_buttons_group.buttons()[0].setChecked(True)
         nav_layout.addStretch()
         main_layout.addWidget(nav_bar)
         main_layout.addWidget(self.pages_widget)
         
         self.pages_widget.currentChanged.connect(self.on_page_changed)
         self.on_page_changed(0)
 
     def on_page_changed(self, index):
         button_to_check = self.nav_buttons_group.buttons()[index]
         button_to_check.setChecked(True)
         if index == 0:
             self.dashboard_page.refresh_data()
         elif index == 1:
             self.clients_page.client_list_widget.load_clients()
+        elif index == 2:
+            self.animaux_page.load_animaux()
 
     def switch_to_clients(self):
         self.pages_widget.setCurrentIndex(1)
         client_list_widget = self.clients_page.findChild(ClientsListWidget)
         if client_list_widget:
             client_list_widget.show_add_client_dialog()
 
     def switch_to_devis(self):
-        self.pages_widget.setCurrentIndex(2)
+        self.pages_widget.setCurrentIndex(3)
         self.devis_page.show_new_devis_form()
 
 if __name__ == "__main__":
     setup_database()
     app = QApplication(sys.argv)
     app.setStyle("Fusion")
     palette = QPalette()
     palette.setColor(QPalette.ColorRole.Window, QColor(45, 45, 45))
     palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.white)
     palette.setColor(QPalette.ColorRole.Base, QColor(35, 35, 35))
     palette.setColor(QPalette.ColorRole.AlternateBase, QColor(45, 45, 45))
     palette.setColor(QPalette.ColorRole.ToolTipBase, Qt.GlobalColor.white)
     palette.setColor(QPalette.ColorRole.ToolTipText, Qt.GlobalColor.white)
     palette.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.white)
     palette.setColor(QPalette.ColorRole.Button, QColor(45, 45, 45))
     palette.setColor(QPalette.ColorRole.ButtonText, Qt.GlobalColor.white)
     palette.setColor(QPalette.ColorRole.BrightText, Qt.GlobalColor.red)
     palette.setColor(QPalette.ColorRole.Link, QColor(0, 122, 204))
     palette.setColor(QPalette.ColorRole.Highlight, QColor(0, 122, 204))
     palette.setColor(QPalette.ColorRole.HighlightedText, Qt.GlobalColor.black)
     app.setPalette(palette)
     app.setStyleSheet(STYLESHEET)
+
+    conn = sqlite3.connect('anicomp.db')
+    cursor = conn.cursor()
+    cursor.execute("SELECT accessible_mode FROM parametres WHERE id = 1")
+    row = cursor.fetchone()
+    conn.close()
+    if row and row[0]:
+        font = app.font()
+        font.setPointSize(font.pointSize() + 4)
+        app.setFont(font)
+
     window = MainWindow()
     window.show()
     sys.exit(app.exec())
 
EOF
)
