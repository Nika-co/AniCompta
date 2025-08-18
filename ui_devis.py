import sqlite3
import os
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                             QTableWidget, QTableWidgetItem, QHeaderView, QFormLayout, 
                             QLineEdit, QMessageBox, QComboBox, QInputDialog, QDialog, 
                             QDialogButtonBox, QAbstractItemView, QCheckBox)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm

class CatalogueSelectionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Sélectionner un produit du Catalogue")
        self.setMinimumSize(800, 500)
        self.layout = QVBoxLayout(self)
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Nom", "Prix (€)", "Type", "Suivi ?"])
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("alternate-background-color: #f5f5f5;")
        self.layout.addWidget(self.table)
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        self.layout.addWidget(button_box)
        self.load_produits()
        self.selection = []

    def load_produits(self):
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT nom, prix_unitaire, type, est_suivi FROM produits ORDER BY nom")
        rows = cursor.fetchall()
        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            item_nom = QTableWidgetItem(row[0])
            item_nom.setData(Qt.ItemDataRole.UserRole, row)
            self.table.setItem(i, 0, item_nom)
            self.table.setItem(i, 1, QTableWidgetItem(f"{row[1]:.2f}"))
            self.table.setItem(i, 2, QTableWidgetItem(row[2]))
            self.table.setItem(i, 3, QTableWidgetItem("Oui" if row[3] else "Non"))
        conn.close()

    def accept(self):
        selected_rows = self.table.selectionModel().selectedRows()
        for row_index in selected_rows:
            produit_data = self.table.item(row_index.row(), 0).data(Qt.ItemDataRole.UserRole)
            produit = {
                "description": produit_data[0],
                "prix_unitaire": produit_data[1],
                "type": produit_data[2],
                "est_suivi": produit_data[3]
            }
            self.selection.append(produit)
        super().accept()

class DevisPage(QWidget):
    def __init__(self, factures_page_callback):
        super().__init__()
        self.factures_page_callback = factures_page_callback
        self.layout = QVBoxLayout(self)
        title = QLabel("Gestion des Devis")
        title.setObjectName("pageTitle")
        self.layout.addWidget(title)
        
        buttons_layout = QHBoxLayout()
        self.new_devis_button = QPushButton("➕ Nouveau Devis")
        self.new_devis_button.clicked.connect(self.show_new_devis_form)
        buttons_layout.addWidget(self.new_devis_button)
        self.generate_pdf_button = QPushButton("📄 Générer PDF")
        self.generate_pdf_button.clicked.connect(self.generate_pdf)
        buttons_layout.addWidget(self.generate_pdf_button)
        self.change_status_button = QPushButton("🔄 Changer Statut")
        self.change_status_button.clicked.connect(self.change_status)
        buttons_layout.addWidget(self.change_status_button)
        self.transform_button = QPushButton("✅ Transformer en Facture")
        self.transform_button.clicked.connect(self.transform_to_invoice)
        buttons_layout.addWidget(self.transform_button)
        buttons_layout.addStretch()
        self.layout.addLayout(buttons_layout)
        
        self.new_devis_form = QWidget()
        self.setup_new_devis_form()
        self.layout.addWidget(self.new_devis_form)
        self.new_devis_form.hide()

        self.devis_table = QTableWidget()
        self.devis_table.setColumnCount(6)
        self.devis_table.setHorizontalHeaderLabels(["ID", "Numéro", "Client", "Date", "Total (€)", "Statut"])
        self.devis_table.setColumnHidden(0, True)
        self.devis_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.devis_table.setAlternatingRowColors(True)
        self.devis_table.setStyleSheet("alternate-background-color: #f5f5f5;")
        self.devis_table.itemSelectionChanged.connect(self.update_button_state)
        self.layout.addWidget(self.devis_table)
        
        self.load_devis()
        self.update_button_state()
    
    def update_button_state(self):
        selected = len(self.devis_table.selectedItems()) > 0
        self.generate_pdf_button.setEnabled(selected)
        self.change_status_button.setEnabled(selected)
        if selected:
            status = self.devis_table.item(self.devis_table.currentRow(), 5).text()
            self.transform_button.setEnabled(status == "Accepté")
        else:
            self.transform_button.setEnabled(False)

    def change_status(self):
        selected_row = self.devis_table.currentRow()
        if selected_row < 0: return
        devis_id = self.devis_table.item(selected_row, 0).data(Qt.ItemDataRole.UserRole)
        current_status = self.devis_table.item(selected_row, 5).text()
        statuses = ["Brouillon", "Envoyé", "Accepté", "Refusé", "Facturé"]
        new_status, ok = QInputDialog.getItem(self, "Changer le statut", "Nouveau statut:", statuses, statuses.index(current_status), False)
        if ok and new_status:
            conn = sqlite3.connect('anicomp.db')
            cursor = conn.cursor()
            cursor.execute("UPDATE devis SET statut = ? WHERE id = ?", (new_status, devis_id))
            conn.commit()
            conn.close()
            self.load_devis()

    def transform_to_invoice(self):
        selected_row = self.devis_table.currentRow()
        if selected_row < 0: return
        devis_id = self.devis_table.item(selected_row, 0).data(Qt.ItemDataRole.UserRole)
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT client_id, total FROM devis WHERE id = ?", (devis_id,))
        devis_data = cursor.fetchone()
        client_id, total = devis_data
        cursor.execute("SELECT description, quantite, prix_unitaire, est_suivi FROM devis_lignes WHERE devis_id = ?", (devis_id,))
        devis_lignes = cursor.fetchall()
        date_emission = datetime.now()
        date_echeance = date_emission + timedelta(days=30)
        statut_facture = "Non payée"
        numero_facture = f"FACT-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        cursor.execute("""
            INSERT INTO factures (client_id, numero_facture, date_emission, date_echeance, total, statut, devis_origine_id) 
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (client_id, numero_facture, date_emission.strftime("%Y-%m-%d"), date_echeance.strftime("%Y-%m-%d"), 
             total, statut_facture, devis_id))
        facture_id = cursor.lastrowid
        for desc, quantite, prix, est_suivi in devis_lignes:
            cursor.execute("INSERT INTO factures_lignes (facture_id, description, quantite, prix_unitaire, est_suivi) VALUES (?, ?, ?, ?, ?)",
                           (facture_id, desc, quantite, prix, est_suivi))
        cursor.execute("UPDATE devis SET statut = 'Facturé' WHERE id = ?", (devis_id,))
        conn.commit()
        conn.close()
        QMessageBox.information(self, "Succès", f"Le devis a été transformé en facture {numero_facture}")
        self.load_devis()
        self.factures_page_callback()

    def generate_pdf(self):
        selected_items = self.devis_table.selectedItems()
        if not selected_items: return
        selected_row = selected_items[0].row()
        devis_id = self.devis_table.item(selected_row, 0).data(Qt.ItemDataRole.UserRole)
        conn = sqlite3.connect('anicomp.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM parametres WHERE id = 1")
        company_info = cursor.fetchone()
        cursor.execute("SELECT d.numero_devis, d.date_emission, d.total, c.nom, c.prenom, c.adresse, c.ville, c.code_postal FROM devis d JOIN clients c ON d.client_id = c.id WHERE d.id = ?", (devis_id,))
        devis_info = cursor.fetchone()
        cursor.execute("SELECT description, quantite, prix_unitaire FROM devis_lignes WHERE devis_id = ?", (devis_id,))
        lignes_devis = cursor.fetchall()
        conn.close()
        if not company_info or not devis_info: return
        file_path = os.path.join(os.path.expanduser("~"), "Desktop", f"Devis_{devis_info['numero_devis']}.pdf")
        c = canvas.Canvas(file_path, pagesize=A4)
        width, height = A4
        c.setFont("Helvetica-Bold", 16)
        c.drawString(2 * cm, height - 2 * cm, f"DEVIS N° : {devis_info['numero_devis']}")
        c.setFont("Helvetica", 10)
        c.drawString(2 * cm, height - 3.5 * cm, company_info['nom_entreprise'] or "")
        c.drawString(2 * cm, height - 4 * cm, company_info['adresse'] or "")
        c.drawString(12 * cm, height - 3.5 * cm, f"{devis_info['nom']} {devis_info['prenom']}")
        c.drawString(12 * cm, height - 4 * cm, devis_info['adresse'] or "")
        c.drawString(12 * cm, height - 4.5 * cm, f"{devis_info['code_postal'] or ''} {devis_info['ville'] or ''}")
        c.drawString(12 * cm, height - 2 * cm, f"Date : {datetime.strptime(devis_info['date_emission'], '%Y-%m-%d').strftime('%d/%m/%Y')}")
        y_position = height - 7 * cm
        c.setFont("Helvetica-Bold", 10)
        c.drawString(2 * cm, y_position, "Description")
        c.drawString(11 * cm, y_position, "Quantité")
        c.drawString(14 * cm, y_position, "Prix U. (€)")
        c.drawString(17 * cm, y_position, "Total (€)")
        c.line(2 * cm, y_position - 0.2 * cm, width - 2 * cm, y_position - 0.2 * cm)
        y_position -= 0.8 * cm
        c.setFont("Helvetica", 10)
        for ligne in lignes_devis:
            total_ligne = ligne['quantite'] * ligne['prix_unitaire']
            c.drawString(2 * cm, y_position, ligne['description'])
            c.drawString(11 * cm, y_position, str(ligne['quantite']))
            c.drawString(14 * cm, y_position, f"{ligne['prix_unitaire']:.2f}")
            c.drawString(17 * cm, y_position, f"{total_ligne:.2f}")
            y_position -= 0.6 * cm
        c.setFont("Helvetica-Bold", 12)
        c.drawString(14 * cm, y_position - 1 * cm, "TOTAL :")
        c.drawString(17 * cm, y_position - 1 * cm, f"{devis_info['total']:.2f} €")
        c.save()
        QMessageBox.information(self, "Succès", f"Le PDF a été généré sur votre Bureau:\n{file_path}")

    def setup_new_devis_form(self):
        layout = QFormLayout(self.new_devis_form)
        self.client_selector = QComboBox()
        layout.addRow("Client*:", self.client_selector)
        layout.addRow(QLabel("Lignes du devis:"))
        self.lignes_table = QTableWidget()
        self.lignes_table.setColumnCount(5)
        self.lignes_table.setHorizontalHeaderLabels(["Description", "Quantité", "Prix U. (€)", "Total Ligne (€)", "Suivi ?"])
        self.lignes_table.setAlternatingRowColors(True)
        self.lignes_table.setStyleSheet("alternate-background-color: #f5f5f5;")
        self.lignes_table.cellChanged.connect(self.update_line_total)
        layout.addRow(self.lignes_table)
        lignes_buttons_layout = QHBoxLayout()
        add_line_button = QPushButton("➕ Ajouter depuis le Catalogue")
        add_line_button.clicked.connect(self.add_line_from_catalogue)
        add_manual_line_button = QPushButton("Ajouter ligne manuelle")
        add_manual_line_button.clicked.connect(self.add_line)
        remove_line_button = QPushButton("Supprimer la ligne")
        remove_line_button.clicked.connect(self.remove_line)
        lignes_buttons_layout.addWidget(add_line_button)
        lignes_buttons_layout.addWidget(add_manual_line_button)
        lignes_buttons_layout.addWidget(remove_line_button)
        layout.addRow(lignes_buttons_layout)
        self.total_label = QLabel("<b>Total Devis: 0.00 €</b>")
        layout.addRow(self.total_label)
        save_button = QPushButton("Enregistrer le Devis")
        save_button.clicked.connect(self.save_devis)
        layout.addWidget(save_button)
        
    def add_line_from_catalogue(self):
        dialog = CatalogueSelectionDialog(self)
        if dialog.exec():
            for produit in dialog.selection:
                self.add_single_line_to_table(produit, 1, produit.get("est_suivi", 0))

    def add_single_line_to_table(self, produit, quantite, est_suivi):
        row_count = self.lignes_table.rowCount()
        self.lignes_table.insertRow(row_count)
        self.lignes_table.setItem(row_count, 0, QTableWidgetItem(produit["description"]))
        self.lignes_table.setItem(row_count, 1, QTableWidgetItem(str(quantite)))
        self.lignes_table.setItem(row_count, 2, QTableWidgetItem(f"{produit['prix_unitaire']:.2f}"))
        check_item = QTableWidgetItem()
        check_item.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
        check_item.setCheckState(Qt.CheckState.Checked if est_suivi else Qt.CheckState.Unchecked)
        self.lignes_table.setItem(row_count, 4, check_item)

    def load_clients_into_selector(self):
        self.client_selector.clear()
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, nom, prenom FROM clients ORDER BY nom")
        clients = cursor.fetchall()
        for client in clients:
            self.client_selector.addItem(f"{client[1]} {client[2]}", userData=client[0])
        conn.close()

    def add_line(self):
        row_count = self.lignes_table.rowCount()
        self.lignes_table.insertRow(row_count)
        check_item = QTableWidgetItem()
        check_item.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
        check_item.setCheckState(Qt.CheckState.Unchecked)
        self.lignes_table.setItem(row_count, 4, check_item)

    def remove_line(self):
        if self.lignes_table.currentRow() >= 0:
            self.lignes_table.removeRow(self.lignes_table.currentRow())

    def update_line_total(self, row, column):
        if column == 1 or column == 2:
            try:
                qty = float(self.lignes_table.item(row, 1).text().replace(',','.'))
                prix = float(self.lignes_table.item(row, 2).text().replace(',','.'))
                self.lignes_table.setItem(row, 3, QTableWidgetItem(f"{qty * prix:.2f}"))
            except (AttributeError, ValueError):
                self.lignes_table.setItem(row, 3, QTableWidgetItem("0.00"))
            self.update_grand_total()

    def update_grand_total(self):
        total = sum(float(self.lignes_table.item(row, 3).text()) for row in range(self.lignes_table.rowCount()) if self.lignes_table.item(row, 3))
        self.total_label.setText(f"<b>Total Devis: {total:.2f} €</b>")

    def show_new_devis_form(self):
        self.lignes_table.setRowCount(0)
        self.update_grand_total()
        self.load_clients_into_selector()
        self.new_devis_form.setVisible(not self.new_devis_form.isVisible())

    def save_devis(self):
        client_id = self.client_selector.currentData()
        if not client_id:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un client.")
            return
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        numero = f"DEV-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        total_text = self.total_label.text().split('€')[0].split(':')[-1].strip()
        total = float(total_text)
        statut = "Brouillon"
        date_emission = datetime.now().strftime("%Y-%m-%d")
        cursor.execute("INSERT INTO devis (client_id, numero_devis, date_emission, total, statut) VALUES (?, ?, ?, ?, ?)",
                       (client_id, numero, date_emission, total, statut))
        devis_id = cursor.lastrowid
        for row in range(self.lignes_table.rowCount()):
            desc_item = self.lignes_table.item(row, 0)
            if desc_item and desc_item.text().strip():
                desc = desc_item.text().strip()
                qty_item = self.lignes_table.item(row, 1)
                prix_item = self.lignes_table.item(row, 2)
                suivi_item = self.lignes_table.item(row, 4)
                qty = float(qty_item.text().replace(',', '.')) if qty_item and qty_item.text() else 0
                prix = float(prix_item.text().replace(',', '.')) if prix_item and prix_item.text() else 0
                est_suivi = 1 if suivi_item and suivi_item.checkState() == Qt.CheckState.Checked else 0
                cursor.execute("INSERT INTO devis_lignes (devis_id, description, quantite, prix_unitaire, est_suivi) VALUES (?, ?, ?, ?, ?)",
                               (devis_id, desc, qty, prix, est_suivi))
        conn.commit()
        conn.close()
        QMessageBox.information(self, "Succès", f"Le devis {numero} a été enregistré.")
        self.new_devis_form.hide()
        self.load_devis()

    def load_devis(self):
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        query = "SELECT d.id, d.numero_devis, c.nom || ' ' || c.prenom, d.date_emission, d.total, d.statut FROM devis d JOIN clients c ON d.client_id = c.id ORDER BY d.id DESC"
        cursor.execute(query)
        rows = cursor.fetchall()
        self.devis_table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            devis_id = row[0]
            for j, data in enumerate(row):
                item = QTableWidgetItem(f"{data:.2f}" if isinstance(data, float) else str(data))
                if j == 0:
                    item.setData(Qt.ItemDataRole.UserRole, devis_id)
                self.devis_table.setItem(i, j, item)
        conn.close()
