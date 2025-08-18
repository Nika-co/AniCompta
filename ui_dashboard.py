import sqlite3
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QGridLayout,
    QFrame,
    QPushButton,
    QGraphicsDropShadowEffect,
)
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt

class DashboardPage(QWidget):
    def __init__(self, switch_to_clients_callback, switch_to_devis_callback):
        super().__init__()
        self.switch_to_clients_callback = switch_to_clients_callback
        self.switch_to_devis_callback = switch_to_devis_callback
        self.layout = QVBoxLayout(self)
        title = QLabel("Tableau de Bord")
        title.setObjectName("pageTitle")
        self.layout.addWidget(title)
        grid_layout = QGridLayout()
        self.revenue_month_widget = self.create_metric_widget("Chiffre d'Affaires (Mois)", "0.00 €")
        self.revenue_year_widget = self.create_metric_widget("Chiffre d'Affaires (Année)", "0.00 €")
        self.pending_quotes_widget = self.create_metric_widget("Devis en attente", "0")
        self.unpaid_invoices_widget = self.create_metric_widget("Factures impayées", "0")
        grid_layout.addWidget(self.revenue_month_widget, 0, 0)
        grid_layout.addWidget(self.revenue_year_widget, 0, 1)
        grid_layout.addWidget(self.pending_quotes_widget, 1, 0)
        grid_layout.addWidget(self.unpaid_invoices_widget, 1, 1)
        self.layout.addLayout(grid_layout)
        shortcuts_title = QLabel("Accès Rapide")
        shortcuts_title.setObjectName("pageTitle")
        shortcuts_title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.layout.addWidget(shortcuts_title)
        shortcuts_layout = QHBoxLayout()
        add_client_button = QPushButton("➕ Nouveau Client")
        add_client_button.clicked.connect(self.switch_to_clients_callback)
        add_devis_button = QPushButton("📄 Nouveau Devis")
        add_devis_button.clicked.connect(self.switch_to_devis_callback)
        shortcuts_layout.addWidget(add_client_button)
        shortcuts_layout.addWidget(add_devis_button)
        shortcuts_layout.addStretch()
        self.layout.addLayout(shortcuts_layout)
        self.layout.addStretch()

    def create_metric_widget(self, title_text, value_text):
        widget = QFrame()
        widget.setFrameShape(QFrame.Shape.StyledPanel)
        widget.setLineWidth(1)
        layout = QVBoxLayout(widget)
        value_label = QLabel(value_text)
        value_label.setFont(QFont("Arial", 28, QFont.Weight.Bold))
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setObjectName("valueLabel")
        title_label = QLabel(title_text)
        title_label.setFont(QFont("Arial", 12))
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(value_label)
        layout.addWidget(title_label)
        widget.setStyleSheet(
            """
            QFrame { border: 1px solid #444; border-radius: 6px; background-color: #2b2b2b; }
            QLabel#valueLabel { font-size: 28pt; color: #00acc1; }
            QLabel { color: #f0f0f0; }
            """
        )
        shadow = QGraphicsDropShadowEffect(widget)
        shadow.setBlurRadius(15)
        shadow.setOffset(0, 0)
        shadow.setColor(QColor(0, 0, 0, 160))
        widget.setGraphicsEffect(shadow)
        return widget

    def refresh_data(self):
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(total) FROM factures WHERE statut = 'Payée' AND strftime('%Y-%m', date_paiement) = strftime('%Y-%m', 'now', 'localtime')")
        rev_month = cursor.fetchone()[0] or 0
        cursor.execute("SELECT SUM(total) FROM factures WHERE statut = 'Payée' AND strftime('%Y', date_paiement) = strftime('%Y', 'now', 'localtime')")
        rev_year = cursor.fetchone()[0] or 0
        cursor.execute("SELECT COUNT(*) FROM devis WHERE statut IN ('Envoyé', 'Accepté')")
        pending_quotes = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM factures WHERE statut = 'Non payée'")
        unpaid_invoices = cursor.fetchone()[0]
        conn.close()
        self.revenue_month_widget.findChild(QLabel, "valueLabel").setText(f"{rev_month:.2f} €")
        self.revenue_year_widget.findChild(QLabel, "valueLabel").setText(f"{rev_year:.2f} €")
        self.pending_quotes_widget.findChild(QLabel, "valueLabel").setText(str(pending_quotes))
        self.unpaid_invoices_widget.findChild(QLabel, "valueLabel").setText(str(unpaid_invoices))