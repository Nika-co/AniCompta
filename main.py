import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QStackedWidget, QLabel, QStyle, QButtonGroup
from PyQt6.QtGui import QFont, QIcon

# On importe nos modules personnalisés
from database import setup_database
from ui_dashboard import DashboardPage
from ui_clients import ClientsPage, ClientsListWidget
from ui_devis import DevisPage
from ui_factures import FacturesPage
from ui_settings import SettingsPage
from ui_catalogue import CataloguePage

STYLESHEET = """
    QWidget {
        font-family: Segoe UI;
        font-size: 10pt;
    }
    #NavBar {
        background-color: #e8eaf6;
    }
    #AppName {
        font-size: 16pt;
        font-weight: bold;
        color: #3f51b5;
        padding-bottom: 10px;
    }
    #NavBar QPushButton {
        background-color: #e8eaf6;
        border: none;
        padding: 10px;
        text-align: left;
        font-size: 11pt;
        color: #3f51b5;
        border-radius: 5px;
    }
    #NavBar QPushButton:hover {
        background-color: #c5cae9;
    }
    #NavBar QPushButton:checked {
        background-color: #3f51b5;
        color: white;
    }
    QPushButton {
        background-color: #3f51b5;
        color: white;
        border-radius: 4px;
        padding: 8px 12px;
        font-size: 10pt;
        font-weight: bold;
    }
    QPushButton:hover {
        background-color: #303f9f;
    }
    QLabel[objectName="pageTitle"] {
        font-size: 16pt;
        font-weight: bold;
        color: #303f9f;
        padding-bottom: 10px;
    }
    QHeaderView::section {
        background-color: #c5cae9;
        padding: 4px;
        border: 1px solid #aab2d7;
        font-size: 10pt;
        font-weight: bold;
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
        self.dashboard_page = DashboardPage(self.switch_to_clients, self.switch_to_devis)
        self.catalogue_page = CataloguePage()

        self.pages_widget.addWidget(self.dashboard_page)
        self.pages_widget.addWidget(self.clients_page)
        self.pages_widget.addWidget(self.devis_page)
        self.pages_widget.addWidget(self.factures_page)
        self.pages_widget.addWidget(self.catalogue_page)
        self.pages_widget.addWidget(QLabel("Page Comptabilité (en construction)"))
        self.pages_widget.addWidget(self.settings_page)

        buttons_info = {
            "Tableau de Bord": 0,
            "Clients": 1,
            "Devis": 2,
            "Factures": 3,
            "Catalogue": 4,
            "Comptabilité": 5,
            "Paramètres": 6,
        }
        icon_map = {
            "Tableau de Bord": QStyle.StandardPixmap.SP_ComputerIcon,
            "Clients": QStyle.StandardPixmap.SP_DirHomeIcon,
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

    def switch_to_clients(self):
        self.pages_widget.setCurrentIndex(1)
        client_list_widget = self.clients_page.findChild(ClientsListWidget)
        if client_list_widget:
            client_list_widget.show_add_client_dialog()

    def switch_to_devis(self):
        self.pages_widget.setCurrentIndex(2)
        self.devis_page.show_new_devis_form()

if __name__ == "__main__":
    setup_database()
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())