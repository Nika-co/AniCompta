import sqlite3
import os
from datetime import datetime
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
                             QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QInputDialog)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm

class FacturesPage(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QVBoxLayout(self)
        title = QLabel("Gestion des Factures")
        title.setObjectName("pageTitle")
        self.layout.addWidget(title)

        buttons_layout = QHBoxLayout()
        self.generate_pdf_button = QPushButton("📄 Générer PDF")
        self.generate_pdf_button.clicked.connect(self.generate_pdf)
        buttons_layout.addWidget(self.generate_pdf_button)
        self.change_status_button = QPushButton("🔄 Changer Statut")
        self.change_status_button.clicked.connect(self.change_status)
        buttons_layout.addWidget(self.change_status_button)
        buttons_layout.addStretch()
        self.layout.addLayout(buttons_layout)

        self.factures_table = QTableWidget()
        self.factures_table.setColumnCount(6)
        self.factures_table.setHorizontalHeaderLabels(["ID", "Numéro", "Client", "Date", "Total (€)", "Statut"])
        self.factures_table.setColumnHidden(0, True)
        self.factures_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.factures_table.setAlternatingRowColors(True)
        self.factures_table.setStyleSheet("alternate-background-color: #f5f5f5;")
        self.factures_table.itemSelectionChanged.connect(self.update_button_state)
        self.layout.addWidget(self.factures_table)

        self.load_factures()
        self.update_button_state()

    def update_button_state(self):
        selected = len(self.factures_table.selectedItems()) > 0
        self.generate_pdf_button.setEnabled(selected)
        self.change_status_button.setEnabled(selected)

    def change_status(self):
        selected_row = self.factures_table.currentRow()
        if selected_row < 0: return

        facture_id = self.factures_table.item(selected_row, 0).data(Qt.ItemDataRole.UserRole)
        current_status = self.factures_table.item(selected_row, 5).text()
        statuses = ["Non payée", "Payée", "Annulée"]
        
        try:
            current_index = statuses.index(current_status)
        except ValueError:
            current_index = 0
        
        new_status, ok = QInputDialog.getItem(self, "Changer le statut", "Nouveau statut:", statuses, current_index, False)
        
        if ok and new_status and new_status != current_status:
            conn = sqlite3.connect('anicomp.db')
            cursor = conn.cursor()
            
            if new_status == "Payée":
                date_paiement = datetime.now().strftime("%Y-%m-%d")
                cursor.execute("UPDATE factures SET statut = ?, date_paiement = ? WHERE id = ?", (new_status, date_paiement, facture_id))
                # On appelle la nouvelle fonction pour créer les crédits
                self.credit_services_from_invoice(facture_id, cursor)
            else:
                cursor.execute("UPDATE factures SET statut = ?, date_paiement = NULL WHERE id = ?", (new_status, facture_id))

            conn.commit()
            conn.close()
            self.load_factures()

    def credit_services_from_invoice(self, facture_id, cursor):
        # Récupère l'ID du client pour cette facture
        cursor.execute("SELECT client_id FROM factures WHERE id = ?", (facture_id,))
        client_id_result = cursor.fetchone()
        if not client_id_result: return
        client_id = client_id_result[0]

        # Trouve toutes les lignes de cette facture qui doivent être suivies
        cursor.execute("SELECT description, quantite, prix_unitaire FROM factures_lignes WHERE facture_id = ? AND est_suivi = 1", (facture_id,))
        lignes_a_suivre = cursor.fetchall()
        
        date_achat = datetime.now().strftime("%Y-%m-%d")

        for description, quantite, prix_unitaire in lignes_a_suivre:
            # Pour chaque ligne, on cherche le produit correspondant dans le catalogue
            cursor.execute("SELECT type, nombre_seances FROM produits WHERE nom = ?", (description,))
            produit_info = cursor.fetchone()
            
            if produit_info:
                type_produit, nombre_seances = produit_info
                
                type_credit = ""
                valeur_initiale = 0

                if type_produit == "Forfait":
                    type_credit = "séance"
                    valeur_initiale = int(nombre_seances * quantite)
                else: # Pour les "Frais" ou autres services suivis en montant
                    type_credit = "montant"
                    valeur_initiale = float(prix_unitaire * quantite)
                
                if valeur_initiale > 0:
                    cursor.execute("""
                        INSERT INTO credits_clients 
                        (client_id, produit_nom, facture_id, type_credit, valeur_initiale, valeur_restante, date_achat)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (client_id, description, facture_id, type_credit, valeur_initiale, valeur_initiale, date_achat))

    def generate_pdf(self):
        selected_items = self.factures_table.selectedItems()
        if not selected_items: return
        selected_row = selected_items[0].row()
        facture_id = self.factures_table.item(selected_row, 0).data(Qt.ItemDataRole.UserRole)
        conn = sqlite3.connect('anicomp.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM parametres WHERE id = 1")
        company_info = cursor.fetchone()
        cursor.execute("""
            SELECT f.numero_facture, f.date_emission, f.date_echeance, f.total, 
                   c.nom, c.prenom, c.adresse, c.ville, c.code_postal
            FROM factures f JOIN clients c ON f.client_id = c.id WHERE f.id = ?
        """, (facture_id,))
        facture_info = cursor.fetchone()
        cursor.execute("SELECT description, quantite, prix_unitaire FROM factures_lignes WHERE facture_id = ?", (facture_id,))
        lignes_facture = cursor.fetchall()
        conn.close()

        if not company_info or not facture_info: return

        file_path = os.path.join(os.path.expanduser("~"), "Desktop", f"Facture_{facture_info['numero_facture']}.pdf")
        c = canvas.Canvas(file_path, pagesize=A4)
        width, height = A4
        c.setFont("Helvetica-Bold", 16)
        c.drawString(2 * cm, height - 2 * cm, f"FACTURE N° : {facture_info['numero_facture']}")
        c.setFont("Helvetica", 10)
        c.drawString(2 * cm, height - 3.5 * cm, company_info['nom_entreprise'] or "")
        c.drawString(2 * cm, height - 4 * cm, company_info['adresse'] or "")
        c.drawString(12 * cm, height - 3.5 * cm, f"{facture_info['nom']} {facture_info['prenom']}")
        c.drawString(12 * cm, height - 4 * cm, facture_info['adresse'] or "")
        c.drawString(12 * cm, height - 4.5 * cm, f"{facture_info['code_postal'] or ''} {facture_info['ville'] or ''}")
        c.drawString(12 * cm, height - 2 * cm, f"Date d'émission : {datetime.strptime(facture_info['date_emission'], '%Y-%m-%d').strftime('%d/%m/%Y')}")
        if facture_info['date_echeance']:
            c.drawString(12 * cm, height - 2.5 * cm, f"Date d'échéance : {datetime.strptime(facture_info['date_echeance'], '%Y-%m-%d').strftime('%d/%m/%Y')}")
        
        y_position = height - 7 * cm
        c.setFont("Helvetica-Bold", 10)
        c.drawString(2 * cm, y_position, "Description")
        c.drawString(11 * cm, y_position, "Quantité")
        c.drawString(14 * cm, y_position, "Prix U. (€)")
        c.drawString(17 * cm, y_position, "Total (€)")
        c.line(2 * cm, y_position - 0.2 * cm, width - 2 * cm, y_position - 0.2 * cm)
        y_position -= 0.8 * cm
        c.setFont("Helvetica", 10)
        for ligne in lignes_facture:
            total_ligne = ligne['quantite'] * ligne['prix_unitaire']
            c.drawString(2 * cm, y_position, ligne['description'])
            c.drawString(11 * cm, y_position, str(ligne['quantite']))
            c.drawString(14 * cm, y_position, f"{ligne['prix_unitaire']:.2f}")
            c.drawString(17 * cm, y_position, f"{total_ligne:.2f}")
            y_position -= 0.6 * cm
        
        c.setFont("Helvetica-Bold", 12)
        c.drawString(14 * cm, y_position - 1 * cm, "TOTAL :")
        c.drawString(17 * cm, y_position - 1 * cm, f"{facture_info['total']:.2f} €")
        c.save()
        QMessageBox.information(self, "Succès", f"La facture PDF a été générée sur votre Bureau:\n{file_path}")

    def load_factures(self):
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        query = "SELECT f.id, f.numero_facture, c.nom || ' ' || c.prenom, f.date_emission, f.total, f.statut FROM factures f JOIN clients c ON f.client_id = c.id ORDER BY f.id DESC"
        cursor.execute(query)
        rows = cursor.fetchall()
        self.factures_table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            facture_id = row[0]
            for j, data in enumerate(row):
                item = QTableWidgetItem(f"{data:.2f}" if isinstance(data, float) else str(data))
                if j == 0:
                    item.setData(Qt.ItemDataRole.UserRole, facture_id)
                self.factures_table.setItem(i, j, item)
        conn.close()