import sqlite3
import os
import shutil
from datetime import datetime
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QStackedWidget,
                             QLabel, QTableWidget, QTableWidgetItem, QFormLayout, QLineEdit,
                             QMessageBox, QTextEdit, QTabWidget, QHeaderView,
                             QInputDialog, QSplitter, QDialog, QDialogButtonBox,
                             QDateEdit, QRadioButton, QDoubleSpinBox, QButtonGroup, QFileDialog,
                             QFrame, QScrollArea, QListWidget, QListWidgetItem, QGraphicsDropShadowEffect)
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt, QDate

class DocumentCardWidget(QFrame):
    def __init__(self, numero, date, total, statut):
        super().__init__()
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setLineWidth(1)
        self.setMinimumHeight(80)

        statut_colors = {
            "Accepté": "#4CAF50", "Payée": "#4CAF50", "Envoyé": "#2196F3",
            "Non payée": "#FF9800", "Facturé": "#607D8B", "Brouillon": "#9E9E9E",
            "Refusé": "#F44336", "Annulée": "#F44336"
        }
        statut_color = statut_colors.get(statut, "#000000")

        self.setStyleSheet(f"""
            QFrame {{ border: 1px solid #444; border-radius: 6px; background-color: #2b2b2b; }}
            #statutLabel {{ color: {statut_color}; font-weight: bold; }}
        """)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(10)
        shadow.setOffset(0, 0)
        shadow.setColor(QColor(0, 0, 0, 160))
        self.setGraphicsEffect(shadow)

        main_layout = QHBoxLayout(self)
        info_layout = QVBoxLayout()
        numero_label = QLabel(f"<b>{numero}</b>")
        date_label = QLabel(date)
        info_layout.addWidget(numero_label)
        info_layout.addWidget(date_label)
        
        total_label = QLabel(f"<b>{total:.2f} €</b>")
        total_label.setFont(QFont("Arial", 14))
        
        statut_label = QLabel(statut.upper())
        statut_label.setObjectName("statutLabel")

        main_layout.addLayout(info_layout)
        main_layout.addStretch()
        main_layout.addWidget(total_label)
        main_layout.addWidget(statut_label)

class ClientListCardWidget(QFrame):
    def __init__(self, nom, prenom, email, telephone):
        super().__init__()
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setLineWidth(1)
        
        self.nom = nom
        self.prenom = prenom
        self.email = email or ""
        self.telephone = telephone or ""

        main_layout = QVBoxLayout(self)
        nom_label = QLabel(f"<b>{self.nom.upper()} {self.prenom}</b>")
        nom_label.setFont(QFont("Segoe UI", 11))
        email_label = QLabel(self.email)
        tel_label = QLabel(self.telephone)
        
        main_layout.addWidget(nom_label)
        main_layout.addWidget(email_label)
        main_layout.addWidget(tel_label)
        
        self.setStyleSheet("""
            QFrame { border: 1px solid #444; border-radius: 6px; background-color: #2b2b2b; padding: 8px; }
            QFrame:hover { background-color: #323232; }
        """)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(8)
        shadow.setOffset(0, 0)
        shadow.setColor(QColor(0, 0, 0, 160))
        self.setGraphicsEffect(shadow)

    def get_searchable_text(self):
        return f"{self.nom} {self.prenom} {self.email} {self.telephone}".lower()

class AddAnimalDialog(QDialog):
    def __init__(self, client_id, animal_id=None, parent=None):
        super().__init__(parent)
        self.client_id = client_id
        self.animal_id = animal_id
        self.is_edit_mode = self.animal_id is not None
        
        title = "Modifier la Fiche Animal" if self.is_edit_mode else "Ajouter un nouvel animal"
        self.setWindowTitle(title)
        self.setMinimumSize(800, 500)
        self.layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        self.layout.addWidget(self.tabs)
        self.tab_generales = QWidget()
        self.tab_sante = QWidget()
        self.tab_comportement = QWidget()
        self.tabs.addTab(self.tab_generales, "Informations Générales")
        self.tabs.addTab(self.tab_sante, "Santé & Bien-être")
        self.tabs.addTab(self.tab_comportement, "Comportement & Habitudes")
        self.create_generales_tab()
        self.create_sante_tab()
        self.create_comportement_tab()
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        button_box.button(QDialogButtonBox.StandardButton.Save).setText("Enregistrer")
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        self.layout.addWidget(button_box)
        if self.is_edit_mode:
            self.load_animal_data()

    def create_generales_tab(self):
        layout = QFormLayout(self.tab_generales)
        self.nom_input = QLineEdit()
        espece_layout = QHBoxLayout()
        self.espece_chien = QRadioButton("Chien")
        self.espece_chat = QRadioButton("Chat")
        self.espece_nac = QRadioButton("NAC")
        espece_layout.addWidget(self.espece_chien)
        espece_layout.addWidget(self.espece_chat)
        espece_layout.addWidget(self.espece_nac)
        self.espece_group = QButtonGroup(self)
        self.espece_group.addButton(self.espece_chien)
        self.espece_group.addButton(self.espece_chat)
        self.espece_group.addButton(self.espece_nac)
        self.espece_nac_details_input = QLineEdit()
        self.espece_nac_details_input.setPlaceholderText("Préciser l'espèce (ex: Lapin, Perroquet...)")
        self.espece_nac_details_input.hide()
        self.espece_nac.toggled.connect(self.espece_nac_details_input.setVisible)
        self.race_input = QLineEdit()
        self.couleur_input = QLineEdit()
        self.date_naissance_input = QDateEdit()
        self.date_naissance_input.setDisplayFormat("dd/MM/yyyy")
        self.date_naissance_input.setDate(QDate.currentDate())
        sexe_layout = QHBoxLayout()
        self.sexe_male = QRadioButton("Mâle")
        self.sexe_femelle = QRadioButton("Femelle")
        sexe_layout.addWidget(self.sexe_male)
        sexe_layout.addWidget(self.sexe_femelle)
        self.sexe_group = QButtonGroup(self)
        self.sexe_group.addButton(self.sexe_male)
        self.sexe_group.addButton(self.sexe_femelle)
        id_layout = QHBoxLayout()
        self.id_puce = QRadioButton("Puce")
        self.id_tatouage = QRadioButton("Tatouage")
        id_layout.addWidget(self.id_puce)
        id_layout.addWidget(self.id_tatouage)
        self.id_group = QButtonGroup(self)
        self.id_group.addButton(self.id_puce)
        self.id_group.addButton(self.id_tatouage)
        self.num_id_input = QLineEdit()
        layout.addRow("Nom*:", self.nom_input)
        layout.addRow("Espèce*:", espece_layout)
        layout.addRow(self.espece_nac_details_input)
        layout.addRow("Race:", self.race_input)
        layout.addRow("Couleur de la robe:", self.couleur_input)
        layout.addRow("Date de naissance:", self.date_naissance_input)
        layout.addRow("Sexe*:", sexe_layout)
        layout.addRow("Type d'identification:", id_layout)
        layout.addRow("Numéro d'identification:", self.num_id_input)

    def create_sante_tab(self):
        layout = QFormLayout(self.tab_sante)
        self.poids_input = QDoubleSpinBox()
        self.poids_input.setSuffix(" kg")
        self.poids_input.setRange(0, 200)
        sterilise_layout = QHBoxLayout()
        self.sterilise_oui = QRadioButton("Oui")
        self.sterilise_non = QRadioButton("Non")
        sterilise_layout.addWidget(self.sterilise_oui)
        sterilise_layout.addWidget(self.sterilise_non)
        self.sterilise_group = QButtonGroup(self)
        self.sterilise_group.addButton(self.sterilise_oui)
        self.sterilise_group.addButton(self.sterilise_non)
        self.date_sterilisation_input = QDateEdit()
        self.date_sterilisation_input.setDisplayFormat("dd/MM/yyyy")
        self.notes_sante_input = QTextEdit()
        self.notes_alimentation_input = QTextEdit()
        layout.addRow("Poids:", self.poids_input)
        layout.addRow("Stérilisé:", sterilise_layout)
        layout.addRow("Date de stérilisation:", self.date_sterilisation_input)
        layout.addRow("Notes sur la santé/traitements:", self.notes_sante_input)
        layout.addRow("Informations sur l'alimentation:", self.notes_alimentation_input)

    def create_comportement_tab(self):
        layout = QFormLayout(self.tab_comportement)
        congeneres_layout = QHBoxLayout()
        self.ok_congeneres_oui = QRadioButton("Oui")
        self.ok_congeneres_non = QRadioButton("Non")
        congeneres_layout.addWidget(self.ok_congeneres_oui)
        congeneres_layout.addWidget(self.ok_congeneres_non)
        self.congeneres_group = QButtonGroup(self)
        self.congeneres_group.addButton(self.ok_congeneres_oui)
        self.congeneres_group.addButton(self.ok_congeneres_non)
        self.notes_comportement_input = QTextEdit()
        layout.addRow("OK congénères:", congeneres_layout)
        layout.addRow("Notes sur le comportement/habitudes:", self.notes_comportement_input)

    def load_animal_data(self):
        conn = sqlite3.connect('anicomp.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM animaux WHERE id = ?", (self.animal_id,))
        data = cursor.fetchone()
        conn.close()
        if not data: return
        self.nom_input.setText(data["nom"])
        if data["espece"] == "Chien": self.espece_chien.setChecked(True)
        elif data["espece"] == "Chat": self.espece_chat.setChecked(True)
        elif data["espece"] and data["espece"].startswith("NAC"):
            self.espece_nac.setChecked(True)
            details = data["espece"].replace("NAC", "").replace("(", "").replace(")", "").strip()
            self.espece_nac_details_input.setText(details)
        self.race_input.setText(data["race"])
        self.couleur_input.setText(data["couleur_robe"])
        if data["date_naissance"]: self.date_naissance_input.setDate(QDate.fromString(data["date_naissance"], "yyyy-MM-dd"))
        if data["sexe"] == "Mâle": self.sexe_male.setChecked(True)
        elif data["sexe"] == "Femelle": self.sexe_femelle.setChecked(True)
        if data["type_identification"] == "Puce": self.id_puce.setChecked(True)
        elif data["type_identification"] == "Tatouage": self.id_tatouage.setChecked(True)
        self.num_id_input.setText(data["numero_identification"])
        if data["sterilise"] == "Oui": self.sterilise_oui.setChecked(True)
        elif data["sterilise"] == "Non": self.sterilise_non.setChecked(True)
        if data["date_sterilisation"]: self.date_sterilisation_input.setDate(QDate.fromString(data["date_sterilisation"], "yyyy-MM-dd"))
        self.poids_input.setValue(data["poids"] or 0)
        if data["ok_congeneres"] == "Oui": self.ok_congeneres_oui.setChecked(True)
        elif data["ok_congeneres"] == "Non": self.ok_congeneres_non.setChecked(True)
        self.notes_sante_input.setText(data["notes_sante"])
        self.notes_alimentation_input.setText(data["notes_alimentation"])
        self.notes_comportement_input.setText(data["notes_comportement"])

    def accept(self):
        if not self.espece_group.checkedButton():
            QMessageBox.warning(self, "Champ Obligatoire", "Veuillez sélectionner une espèce.")
            return
        if not self.sexe_group.checkedButton():
            QMessageBox.warning(self, "Champ Obligatoire", "Veuillez sélectionner un sexe.")
            return
        nom = self.nom_input.text().strip()
        if not nom:
            QMessageBox.warning(self, "Erreur", "Le nom de l'animal est obligatoire.")
            return

        espece = self.espece_group.checkedButton().text()
        if espece == "NAC":
            details_nac = self.espece_nac_details_input.text().strip()
            espece = f"NAC ({details_nac})" if details_nac else "NAC"
        
        sexe = self.sexe_group.checkedButton().text()
        type_id = self.id_group.checkedButton().text() if self.id_group.checkedButton() else ""
        sterilise = self.sterilise_group.checkedButton().text() if self.sterilise_group.checkedButton() else ""
        ok_congeneres = self.congeneres_group.checkedButton().text() if self.congeneres_group.checkedButton() else ""

        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        
        params = (
            nom, espece, self.race_input.text(), sexe, self.couleur_input.text(),
            self.date_naissance_input.date().toString("yyyy-MM-dd"), sterilise,
            self.date_sterilisation_input.date().toString("yyyy-MM-dd"), type_id, self.num_id_input.text(),
            self.poids_input.value(), ok_congeneres, self.notes_comportement_input.toPlainText(),
            self.notes_alimentation_input.toPlainText(), self.notes_sante_input.toPlainText()
        )

        if self.is_edit_mode:
            query = """
                UPDATE animaux SET nom=?, espece=?, race=?, sexe=?, couleur_robe=?, date_naissance=?, 
                                 sterilise=?, date_sterilisation=?, type_identification=?, numero_identification=?, 
                                 poids=?, ok_congeneres=?, notes_comportement=?, notes_alimentation=?, notes_sante=?
                WHERE id=?
            """
            cursor.execute(query, params + (self.animal_id,))
            QMessageBox.information(self, "Succès", f"L'animal '{nom}' a été mis à jour.")
        else:
            query = """
                INSERT INTO animaux (client_id, nom, espece, race, sexe, couleur_robe, date_naissance, sterilise, 
                                     date_sterilisation, type_identification, numero_identification, poids, 
                                     ok_congeneres, notes_comportement, notes_alimentation, notes_sante)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            cursor.execute(query, (self.client_id,) + params)
            QMessageBox.information(self, "Succès", f"L'animal '{nom}' a été ajouté.")
        
        conn.commit()
        conn.close()
        super().accept()

class AddClientDialog(QDialog):
    def __init__(self, client_id=None, parent=None):
        super().__init__(parent)
        self.client_id = client_id
        self.is_edit_mode = client_id is not None
        
        title = "Modifier la Fiche Client" if self.is_edit_mode else "Ajouter un nouveau client"
        self.setWindowTitle(title)
        self.setMinimumSize(800, 500)
        self.layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        self.layout.addWidget(self.tabs)
        self.tab_info_client = QWidget()
        self.tab_contact_urgence = QWidget()
        self.tab_infos_internes = QWidget()
        self.tab_entreprise = QWidget()
        self.tabs.addTab(self.tab_info_client, "Informations Client")
        self.tabs.addTab(self.tab_contact_urgence, "Contact d'Urgence")
        self.tabs.addTab(self.tab_infos_internes, "Informations Internes")
        self.tabs.addTab(self.tab_entreprise, "Informations Entreprise")
        self.create_info_client_tab()
        self.create_contact_urgence_tab()
        self.create_infos_internes_tab()
        self.create_entreprise_tab()
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        button_box.button(QDialogButtonBox.StandardButton.Save).setText("Enregistrer")
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        self.layout.addWidget(button_box)

        if self.is_edit_mode:
            self.load_client_data()

    def create_info_client_tab(self):
        layout = QFormLayout(self.tab_info_client)
        self.prenom_input = QLineEdit()
        self.nom_input = QLineEdit()
        self.email_input = QLineEdit()
        self.tel1_input = QLineEdit()
        self.tel2_input = QLineEdit()
        self.adresse_input = QLineEdit()
        self.complement_input = QLineEdit()
        self.cp_input = QLineEdit()
        self.ville_input = QLineEdit()
        self.pays_input = QLineEdit()
        layout.addRow("Prénom*:", self.prenom_input)
        layout.addRow("Nom*:", self.nom_input)
        layout.addRow("Email*:", self.email_input)
        layout.addRow("Téléphone 1*:", self.tel1_input)
        layout.addRow("Téléphone 2:", self.tel2_input)
        layout.addRow("Adresse*:", self.adresse_input)
        layout.addRow("Complément:", self.complement_input)
        layout.addRow("Code postal*:", self.cp_input)
        layout.addRow("Ville*:", self.ville_input)
        layout.addRow("Pays:", self.pays_input)

    def create_contact_urgence_tab(self):
        layout = QFormLayout(self.tab_contact_urgence)
        self.urgence_nom_input = QLineEdit()
        self.urgence_tel_input = QLineEdit()
        layout.addRow("Nom du contact d'urgence:", self.urgence_nom_input)
        layout.addRow("Téléphone du contact d'urgence:", self.urgence_tel_input)

    def create_infos_internes_tab(self):
        layout = QFormLayout(self.tab_infos_internes)
        self.notes_input = QTextEdit()
        layout.addRow("Notes internes:", self.notes_input)

    def create_entreprise_tab(self):
        layout = QFormLayout(self.tab_entreprise)
        self.raison_sociale_input = QLineEdit()
        self.immatriculation_input = QLineEdit()
        layout.addRow("Raison sociale*:", self.raison_sociale_input)
        layout.addRow("Numéro d'immatriculation:", self.immatriculation_input)

    def set_data(self, data):
        self.prenom_input.setText(data.get("prenom", ""))
        self.nom_input.setText(data.get("nom", ""))
        self.email_input.setText(data.get("email", ""))
        self.tel1_input.setText(data.get("telephone_1", ""))
        self.tel2_input.setText(data.get("telephone_2", ""))
        self.adresse_input.setText(data.get("adresse", ""))
        self.complement_input.setText(data.get("complement_adresse", ""))
        self.cp_input.setText(data.get("code_postal", ""))
        self.ville_input.setText(data.get("ville", ""))
        self.pays_input.setText(data.get("pays", ""))
        self.urgence_nom_input.setText(data.get("contact_urgence_nom", ""))
        self.urgence_tel_input.setText(data.get("contact_urgence_tel", ""))
        self.notes_input.setText(data.get("notes_internes", ""))
        self.raison_sociale_input.setText(data.get("raison_sociale", ""))
        self.immatriculation_input.setText(data.get("num_immatriculation", ""))
    
    def load_client_data(self):
        conn = sqlite3.connect('anicomp.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clients WHERE id = ?", (self.client_id,))
        data = cursor.fetchone()
        conn.close()
        if data:
            self.set_data(dict(data))

    def get_data(self):
        return {
            "nom": self.nom_input.text().strip(), "prenom": self.prenom_input.text().strip(),
            "email": self.email_input.text().strip(), "telephone_1": self.tel1_input.text().strip(),
            "telephone_2": self.tel2_input.text().strip(), "adresse": self.adresse_input.text().strip(),
            "complement_adresse": self.complement_input.text().strip(), "code_postal": self.cp_input.text().strip(),
            "ville": self.ville_input.text().strip(), "pays": self.pays_input.text().strip(),
            "contact_urgence_nom": self.urgence_nom_input.text().strip(), "contact_urgence_tel": self.urgence_tel_input.text().strip(),
            "notes_internes": self.notes_input.toPlainText().strip(),
            "raison_sociale": self.raison_sociale_input.text().strip(), "num_immatriculation": self.immatriculation_input.text().strip()
        }

    def accept(self):
        data = self.get_data()
        nom_complet = data["nom"] and data["prenom"]
        entreprise_ok = data["raison_sociale"]
        if not nom_complet and not entreprise_ok:
            QMessageBox.warning(self, "Champs Manquants", "Vous devez renseigner soit le 'Nom' et 'Prénom', soit la 'Raison Sociale'.")
            return
        required_fields = {
            "email": "Email", "telephone_1": "Téléphone 1", "adresse": "Adresse",
            "code_postal": "Code postal", "ville": "Ville"
        }
        missing_fields = [label for key, label in required_fields.items() if not data[key]]
        if missing_fields:
            missing_list = "\n- ".join(missing_fields)
            QMessageBox.warning(
                self,
                "Champs Manquants",
                f"Les champs suivants sont obligatoires :\n\n- {missing_list}"
            )
            return
        super().accept()

class ClientDetailWidget(QWidget):
    def __init__(self, client_id):
        super().__init__()
        self.client_id = client_id
        self.layout = QVBoxLayout(self)
        
        action_layout = QHBoxLayout()
        self.edit_client_button = QPushButton("✏️ Modifier le client")
        self.edit_client_button.clicked.connect(self.show_edit_client_dialog)
        action_layout.addWidget(self.edit_client_button)
        action_layout.addStretch()
        self.layout.addLayout(action_layout)
        
        self.tabs = QTabWidget()
        self.infos_animaux_tab = QWidget()
        self.credits_tab = QWidget()
        self.documents_tab = QWidget()

        self.tabs.addTab(self.infos_animaux_tab, "Dossier Client")
        self.tabs.addTab(self.credits_tab, "Crédits & Suivi")
        self.tabs.addTab(self.documents_tab, "Documents")
        self.layout.addWidget(self.tabs)

        self.setup_infos_animaux_tab()
        self.setup_credits_tab()
        self.setup_documents_tab()

        self.load_all_data()

    def load_all_data(self):
        self.load_client_details()
        self.load_animals()
        self.load_credits()
        self.load_devis_summary()
        self.load_factures_summary()
        self.load_documents()

    def show_edit_client_dialog(self):
        dialog = AddClientDialog(client_id=self.client_id, parent=self)
        if dialog.exec():
            new_data = dialog.get_data()
            conn = sqlite3.connect('anicomp.db')
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE clients SET
                nom=?, prenom=?, email=?, telephone_1=?, telephone_2=?, adresse=?, 
                complement_adresse=?, code_postal=?, ville=?, pays=?, contact_urgence_nom=?, 
                contact_urgence_tel=?, notes_internes=?, raison_sociale=?, num_immatriculation=?
                WHERE id=?
            """, (
                new_data["nom"], new_data["prenom"], new_data["email"], new_data["telephone_1"],
                new_data["telephone_2"], new_data["adresse"], new_data["complement_adresse"],
                new_data["code_postal"], new_data["ville"], new_data["pays"], 
                new_data["contact_urgence_nom"], new_data["contact_urgence_tel"],
                new_data["notes_internes"], new_data["raison_sociale"],
                new_data["num_immatriculation"], self.client_id
            ))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Succès", "La fiche client a été mise à jour.")
            self.load_all_data()

    def setup_infos_animaux_tab(self):
        layout = QVBoxLayout(self.infos_animaux_tab)
        self.client_info_label = QLabel()
        self.client_info_label.setFont(QFont("Arial", 16))
        self.client_info_label.setWordWrap(True)
        layout.addWidget(self.client_info_label)
        
        animaux_title = QLabel("Animaux du client")
        animaux_title.setObjectName("pageTitle")
        layout.addWidget(animaux_title)
        
        self.animaux_table = QTableWidget()
        self.animaux_table.setColumnCount(4)
        self.animaux_table.setHorizontalHeaderLabels(["ID", "Nom", "Espèce", "Race"])
        self.animaux_table.setColumnHidden(0, True)
        self.animaux_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.animaux_table.setAlternatingRowColors(True)
        self.animaux_table.setStyleSheet("alternate-background-color: #f5f5f5;")
        self.animaux_table.itemSelectionChanged.connect(self.update_animal_buttons_state)
        layout.addWidget(self.animaux_table)
        
        animal_buttons_layout = QHBoxLayout()
        self.add_animal_button = QPushButton("➕ Ajouter un animal")
        self.add_animal_button.clicked.connect(self.show_add_animal_dialog)
        self.edit_animal_button = QPushButton("✏️ Modifier l'animal")
        self.edit_animal_button.clicked.connect(self.show_edit_animal_dialog)
        self.edit_animal_button.setEnabled(False)
        animal_buttons_layout.addWidget(self.add_animal_button)
        animal_buttons_layout.addWidget(self.edit_animal_button)
        animal_buttons_layout.addStretch()
        layout.addLayout(animal_buttons_layout)

        devis_title = QLabel("Devis du client")
        devis_title.setObjectName("pageTitle")
        layout.addWidget(devis_title)
        scroll_devis = QScrollArea()
        scroll_devis.setWidgetResizable(True)
        self.devis_cards_widget = QWidget()
        self.devis_cards_layout = QVBoxLayout(self.devis_cards_widget)
        scroll_devis.setWidget(self.devis_cards_widget)
        layout.addWidget(scroll_devis)

        factures_title = QLabel("Factures du client")
        factures_title.setObjectName("pageTitle")
        layout.addWidget(factures_title)
        scroll_factures = QScrollArea()
        scroll_factures.setWidgetResizable(True)
        self.factures_cards_widget = QWidget()
        self.factures_cards_layout = QVBoxLayout(self.factures_cards_widget)
        scroll_factures.setWidget(self.factures_cards_widget)
        layout.addWidget(scroll_factures)

    def update_animal_buttons_state(self):
        self.edit_animal_button.setEnabled(len(self.animaux_table.selectedItems()) > 0)

    def show_edit_animal_dialog(self):
        selected_row = self.animaux_table.currentRow()
        if selected_row < 0: return
        animal_id = int(self.animaux_table.item(selected_row, 0).text())
        dialog = AddAnimalDialog(self.client_id, animal_id=animal_id, parent=self)
        if dialog.exec():
            self.load_animals()

    def setup_credits_tab(self):
        layout = QVBoxLayout(self.credits_tab)
        title = QLabel("Suivi des crédits")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        self.credits_table = QTableWidget()
        self.credits_table.setColumnCount(4)
        self.credits_table.setHorizontalHeaderLabels(["Crédit", "Valeur Restante", "Valeur Initiale", "Date d'achat"])
        self.credits_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.credits_table.setAlternatingRowColors(True)
        self.credits_table.setStyleSheet("alternate-background-color: #f5f5f5;")
        layout.addWidget(self.credits_table)
        use_credit_button = QPushButton("➖ Utiliser le crédit sélectionné")
        use_credit_button.clicked.connect(self.use_credit)
        layout.addWidget(use_credit_button)

    def setup_documents_tab(self):
        layout = QVBoxLayout(self.documents_tab)
        title = QLabel("Documents du client")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        self.documents_table = QTableWidget()
        self.documents_table.setColumnCount(2)
        self.documents_table.setHorizontalHeaderLabels(["Nom du Document", "Date d'ajout"])
        self.documents_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.documents_table.setAlternatingRowColors(True)
        self.documents_table.setStyleSheet("alternate-background-color: #f5f5f5;")
        self.documents_table.itemDoubleClicked.connect(self.open_document)
        layout.addWidget(self.documents_table)
        add_doc_button = QPushButton("➕ Ajouter un document")
        add_doc_button.clicked.connect(self.add_document)
        layout.addWidget(add_doc_button)

    def load_client_details(self):
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT nom, prenom, adresse, ville, telephone_1, email FROM clients WHERE id = ?", (self.client_id,))
        client = cursor.fetchone()
        if client:
            details = f"<b>{client[0]} {client[1]}</b><br>{client[2] or ''}, {client[3] or ''}<br>📞 {client[4] or ''}<br>📧 {client[5] or ''}"
            self.client_info_label.setText(details)
        conn.close()

    def load_animals(self):
        self.animaux_table.setRowCount(0)
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, nom, espece, race FROM animaux WHERE client_id = ?", (self.client_id,))
        rows = cursor.fetchall()
        for i, row in enumerate(rows):
            self.animaux_table.insertRow(i)
            for j, data in enumerate(row):
                self.animaux_table.setItem(i, j, QTableWidgetItem(str(data)))
        conn.close()

    def load_devis_summary(self):
        while self.devis_cards_layout.count():
            child = self.devis_cards_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT numero_devis, date_emission, total, statut FROM devis WHERE client_id = ? ORDER BY id DESC LIMIT 5", (self.client_id,))
        rows = cursor.fetchall()
        for numero, date, total, statut in rows:
            date_formatted = datetime.strptime(date, '%Y-%m-%d').strftime('%d/%m/%Y')
            card = DocumentCardWidget(numero, date_formatted, total, statut)
            self.devis_cards_layout.addWidget(card)
        self.devis_cards_layout.addStretch()
        conn.close()

    def load_factures_summary(self):
        while self.factures_cards_layout.count():
            child = self.factures_cards_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT numero_facture, date_emission, total, statut FROM factures WHERE client_id = ? ORDER BY id DESC LIMIT 5", (self.client_id,))
        rows = cursor.fetchall()
        for numero, date, total, statut in rows:
            date_formatted = datetime.strptime(date, '%Y-%m-%d').strftime('%d/%m/%Y')
            card = DocumentCardWidget(numero, date_formatted, total, statut)
            self.factures_cards_layout.addWidget(card)
        self.factures_cards_layout.addStretch()
        conn.close()
    
    def load_credits(self):
        self.credits_table.setRowCount(0)
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, produit_nom, valeur_restante, valeur_initiale, type_credit, date_achat FROM credits_clients WHERE client_id = ? AND valeur_restante > 0 ORDER BY date_achat DESC", (self.client_id,))
        rows = cursor.fetchall()
        for i, row in enumerate(rows):
            credit_id, nom, restante, initiale, type_credit, date_achat = row
            item_nom = QTableWidgetItem(nom)
            item_nom.setData(Qt.ItemDataRole.UserRole, credit_id)
            if type_credit == 'séance':
                item_valeur = QTableWidgetItem(f"{int(restante)} / {int(initiale)}")
                item_initiale = QTableWidgetItem(str(int(initiale)))
            else:
                item_valeur = QTableWidgetItem(f"{restante:.2f}€ / {initiale:.2f}€")
                item_initiale = QTableWidgetItem(f"{initiale:.2f}€")
            item_date = QTableWidgetItem(datetime.strptime(date_achat, '%Y-%m-%d').strftime('%d/%m/%Y'))
            self.credits_table.setItem(i, 0, item_nom)
            self.credits_table.setItem(i, 1, item_valeur)
            self.credits_table.setItem(i, 2, item_initiale)
            self.credits_table.setItem(i, 3, item_date)
        conn.close()

    def use_credit(self):
        selected_row = self.credits_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un crédit dans la liste.")
            return
        credit_id = self.credits_table.item(selected_row, 0).data(Qt.ItemDataRole.UserRole)
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT type_credit, valeur_restante FROM credits_clients WHERE id = ?", (credit_id,))
        credit_info = cursor.fetchone()
        if not credit_info:
            conn.close()
            return
        type_credit, valeur_restante = credit_info
        if type_credit == 'séance':
            cursor.execute("UPDATE credits_clients SET valeur_restante = valeur_restante - 1 WHERE id = ?", (credit_id,))
        elif type_credit == 'montant':
            amount, ok = QInputDialog.getDouble(self, "Décompter un montant", "Montant à utiliser:", 0, 0, valeur_restante, 2)
            if ok and amount > 0:
                cursor.execute("UPDATE credits_clients SET valeur_restante = valeur_restante - ? WHERE id = ?", (amount, credit_id))
        conn.commit()
        conn.close()
        self.load_credits()

    def load_documents(self):
        self.documents_table.setRowCount(0)
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT nom_document, date_ajout, chemin_fichier FROM documents_clients WHERE client_id = ? ORDER BY date_ajout DESC", (self.client_id,))
        rows = cursor.fetchall()
        for row_data in rows:
            row_count = self.documents_table.rowCount()
            self.documents_table.insertRow(row_count)
            nom, date, chemin = row_data
            item_nom = QTableWidgetItem(nom)
            item_nom.setData(Qt.ItemDataRole.UserRole, chemin)
            self.documents_table.setItem(row_count, 0, item_nom)
            self.documents_table.setItem(row_count, 1, QTableWidgetItem(datetime.strptime(date, '%Y-%m-%d').strftime('%d/%m/%Y')))
        conn.close()

    def add_document(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Sélectionner un document", "", "Tous les fichiers (*);;PDF (*.pdf);;Images (*.png *.jpg)")
        if not file_path:
            return
        app_data_path = os.path.join(os.path.expanduser('~'), 'AniComptaData', 'documents', str(self.client_id))
        os.makedirs(app_data_path, exist_ok=True)
        file_name = os.path.basename(file_path)
        destination_path = os.path.join(app_data_path, file_name)
        if os.path.exists(destination_path):
            reply = QMessageBox.question(self, "Fichier existant", "Un fichier avec ce nom existe déjà. Voulez-vous le remplacer ?",
                                         QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.No:
                return
        shutil.copy(file_path, destination_path)
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO documents_clients (client_id, nom_document, chemin_fichier, date_ajout) VALUES (?, ?, ?, ?)",
                       (self.client_id, file_name, destination_path, datetime.now().strftime("%Y-%m-%d")))
        conn.commit()
        conn.close()
        self.load_documents()

    def open_document(self, item):
        file_path = item.data(Qt.ItemDataRole.UserRole)
        try:
            if os.path.exists(file_path):
                os.startfile(file_path)
            else:
                QMessageBox.warning(self, "Erreur", "Le fichier est introuvable.")
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Impossible d'ouvrir le fichier.\nErreur : {e}")
            
    def show_add_animal_dialog(self):
        dialog = AddAnimalDialog(self.client_id, parent=self)
        if dialog.exec():
            self.load_animals()

class ClientsListWidget(QWidget):
    def __init__(self, selection_callback):
        super().__init__()
        self.selection_callback = selection_callback
        self.layout = QVBoxLayout(self)
        title = QLabel("Liste des Clients")
        title.setObjectName("pageTitle")
        self.layout.addWidget(title)
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Rechercher un client...")
        self.search_bar.textChanged.connect(self.filter_clients)
        self.layout.addWidget(self.search_bar)
        self.list_widget = QListWidget()
        self.list_widget.itemClicked.connect(self.on_client_selected)
        self.list_widget.setStyleSheet("QListWidget { border: none; background-color: #f2f2f2; }")
        self.layout.addWidget(self.list_widget)
        add_client_button = QPushButton("➕ Ajouter un client")
        add_client_button.clicked.connect(self.show_add_client_dialog)
        self.layout.addWidget(add_client_button)
        self.load_clients()

    def show_add_client_dialog(self):
        dialog = AddClientDialog(parent=self)
        if dialog.exec():
            data = dialog.get_data()
            conn = sqlite3.connect('anicomp.db')
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO clients (nom, prenom, email, telephone_1, telephone_2,
                                     adresse, complement_adresse, code_postal, ville, pays,
                                     contact_urgence_nom, contact_urgence_tel, notes_internes,
                                     raison_sociale, num_immatriculation, date_creation)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (data["nom"], data["prenom"], data["email"], data["telephone_1"], data["telephone_2"], 
                  data["adresse"], data["complement_adresse"],
                  data["code_postal"], data["ville"], data["pays"], data["contact_urgence_nom"], 
                  data["contact_urgence_tel"], data["notes_internes"], data["raison_sociale"],
                  data["num_immatriculation"], datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            conn.commit()
            conn.close()
            self.load_clients()
            QMessageBox.information(self, "Succès", f"Le client '{data['nom'] or data['raison_sociale']}' a été ajouté.")

    def filter_clients(self, text):
        search_text = text.lower()
        for i in range(self.list_widget.count()):
            list_item = self.list_widget.item(i)
            card_widget = self.list_widget.itemWidget(list_item)
            card_text = card_widget.get_searchable_text()
            if search_text in card_text:
                list_item.setHidden(False)
            else:
                list_item.setHidden(True)

    def on_client_selected(self, item):
        client_id = item.data(Qt.ItemDataRole.UserRole)
        self.selection_callback(client_id)

    def load_clients(self):
        self.list_widget.clear()
        conn = sqlite3.connect('anicomp.db')
        cursor = conn.cursor()
        cursor.execute("SELECT id, nom, prenom, email, telephone_1 FROM clients ORDER BY nom")
        rows = cursor.fetchall()
        for row_data in rows:
            client_id, nom, prenom, email, tel = row_data
            card = ClientListCardWidget(nom, prenom, email, tel)
            list_item = QListWidgetItem(self.list_widget)
            list_item.setSizeHint(card.sizeHint())
            list_item.setData(Qt.ItemDataRole.UserRole, client_id)
            self.list_widget.addItem(list_item)
            self.list_widget.setItemWidget(list_item, card)
        conn.close()

class ClientsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.layout = QHBoxLayout(self)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        self.client_list_widget = ClientsListWidget(self.show_client_detail)
        self.client_list_widget.setMaximumWidth(350)
        self.detail_stack = QStackedWidget()
        placeholder = QLabel("Sélectionnez un client dans la liste pour voir ses informations.")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.detail_stack.addWidget(placeholder)
        splitter.addWidget(self.client_list_widget)
        splitter.addWidget(self.detail_stack)
        splitter.setSizes([300, 700])
        self.layout.addWidget(splitter)
        self.current_detail_widget = None

    def show_client_detail(self, client_id):
        if self.current_detail_widget:
            self.detail_stack.removeWidget(self.current_detail_widget)
            self.current_detail_widget.deleteLater()
        self.current_detail_widget = ClientDetailWidget(client_id)
        self.detail_stack.addWidget(self.current_detail_widget)
        self.detail_stack.setCurrentWidget(self.current_detail_widget)