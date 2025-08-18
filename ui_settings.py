 (cd "$(git rev-parse --show-toplevel)" && git apply --3way <<'EOF' 
diff --git a/ui_settings.py b/ui_settings.py
index 042c8e6cb7a1868b252e7e651eeefaddf1c2178d..abdb1b38be00a85b7fc127e42bc3531362d79616 100644
--- a/ui_settings.py
+++ b/ui_settings.py
@@ -1,179 +1,169 @@
 import sqlite3
-from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
-                             QTableWidget, QTableWidgetItem, QHeaderView, QFormLayout, 
-                             QLineEdit, QMessageBox, QTextEdit, QComboBox, 
-                             QDoubleSpinBox, QSpinBox, QCheckBox, QLabel, QTabWidget)
-from PyQt6.QtGui import QFont
+from PyQt6.QtWidgets import (
+    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
+    QFormLayout, QLineEdit, QMessageBox, QTextEdit,
+    QLabel, QTabWidget, QFileDialog, QCheckBox
+)
+
 
 class CompanyInfoPage(QWidget):
     def __init__(self):
         super().__init__()
         self.layout = QVBoxLayout(self)
-        
+
         form_layout = QFormLayout()
         self.nom_input = QLineEdit()
         self.adresse_input = QLineEdit()
         self.tel_input = QLineEdit()
         self.email_input = QLineEdit()
         self.siret_input = QLineEdit()
 
         form_layout.addRow("Nom de l'entreprise:", self.nom_input)
         form_layout.addRow("Adresse:", self.adresse_input)
         form_layout.addRow("Téléphone:", self.tel_input)
         form_layout.addRow("Email:", self.email_input)
         form_layout.addRow("SIRET:", self.siret_input)
-        
+
         self.layout.addLayout(form_layout)
-        
+
         save_button = QPushButton("Enregistrer les informations")
         save_button.clicked.connect(self.save_settings)
         self.layout.addWidget(save_button)
         self.layout.addStretch()
 
         self.load_settings()
 
     def load_settings(self):
         conn = sqlite3.connect('anicomp.db')
         conn.row_factory = sqlite3.Row
         cursor = conn.cursor()
-        cursor.execute("SELECT * FROM parametres WHERE id = 1")
+        cursor.execute("SELECT nom_entreprise, adresse, telephone, email, siret FROM parametres WHERE id = 1")
         settings = cursor.fetchone()
         if settings:
-            self.nom_input.setText(settings["nom_entreprise"])
-            self.adresse_input.setText(settings["adresse"])
-            self.tel_input.setText(settings["telephone"])
-            self.email_input.setText(settings["email"])
-            self.siret_input.setText(settings["siret"])
+            self.nom_input.setText(settings["nom_entreprise"] or "")
+            self.adresse_input.setText(settings["adresse"] or "")
+            self.tel_input.setText(settings["telephone"] or "")
+            self.email_input.setText(settings["email"] or "")
+            self.siret_input.setText(settings["siret"] or "")
         conn.close()
 
     def save_settings(self):
         conn = sqlite3.connect('anicomp.db')
         cursor = conn.cursor()
-        cursor.execute("""
+        cursor.execute(
+            """
             UPDATE parametres SET
             nom_entreprise = ?, adresse = ?, telephone = ?, email = ?, siret = ?
             WHERE id = 1
-        """, (self.nom_input.text(), self.adresse_input.text(), self.tel_input.text(),
-              self.email_input.text(), self.siret_input.text()))
+            """,
+            (self.nom_input.text(), self.adresse_input.text(), self.tel_input.text(),
+             self.email_input.text(), self.siret_input.text())
+        )
         conn.commit()
         conn.close()
         QMessageBox.information(self, "Succès", "Informations de l'entreprise enregistrées.")
 
-class CataloguePage(QWidget):
+
+class GeneralSettingsPage(QWidget):
     def __init__(self):
         super().__init__()
         self.layout = QVBoxLayout(self)
-        self.form_widget = QWidget()
-        self.setup_form()
-        self.layout.addWidget(self.form_widget)
-        self.form_widget.hide()
-        
-        action_layout = QHBoxLayout()
-        add_button = QPushButton("➕ Ajouter un produit")
-        add_button.clicked.connect(self.show_add_form)
-        action_layout.addWidget(add_button)
-        action_layout.addStretch()
-        self.layout.addLayout(action_layout)
-        
-        self.produits_table = QTableWidget()
-        self.produits_table.setColumnCount(5)
-        self.produits_table.setHorizontalHeaderLabels(["Nom", "Prix (€)", "Type", "Suivi ?", "Nb Séances"])
-        self.produits_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
-        self.produits_table.setAlternatingRowColors(True)
-        self.produits_table.setStyleSheet("alternate-background-color: #f5f5f5;")
-        self.layout.addWidget(self.produits_table)
-        
-        self.load_produits()
-
-    def setup_form(self):
-        form_layout = QFormLayout(self.form_widget)
-        self.nom_input = QLineEdit()
-        self.prix_input = QDoubleSpinBox()
-        self.prix_input.setRange(0, 99999.99)
-        self.prix_input.setSuffix(" €")
-        self.type_input = QComboBox()
-        self.type_input.addItems(["Service", "Forfait", "Frais", "Produit"])
-        
-        self.suivi_checkbox = QCheckBox("Activer le suivi pour ce produit (pour Forfaits ou Provisions)")
-        
-        self.seances_label = QLabel("Nombre de séances :")
-        self.seances_input = QSpinBox()
-        self.seances_input.setRange(0, 100)
-        
-        self.description_input = QTextEdit()
-        
-        form_layout.addRow("Nom*:", self.nom_input)
-        form_layout.addRow("Prix Unitaire*:", self.prix_input)
-        form_layout.addRow("Type*:", self.type_input)
-        form_layout.addRow(self.suivi_checkbox)
-        form_layout.addRow(self.seances_label, self.seances_input)
-        form_layout.addRow("Description:", self.description_input)
-        
+
+        self.accessible_checkbox = QCheckBox("Activer le mode malvoyant")
+        self.layout.addWidget(self.accessible_checkbox)
+
         save_button = QPushButton("Enregistrer")
-        save_button.clicked.connect(self.save_produit)
-        form_layout.addWidget(save_button)
+        save_button.clicked.connect(self.save_settings)
+        self.layout.addWidget(save_button)
+        self.layout.addStretch()
 
-        self.suivi_checkbox.stateChanged.connect(self.on_suivi_changed)
-        self.type_input.currentTextChanged.connect(self.on_suivi_changed)
-        self.on_suivi_changed()
+        self.load_settings()
 
-    def on_suivi_changed(self):
-        is_suivi_active = self.suivi_checkbox.isChecked()
-        is_forfait = self.type_input.currentText() == "Forfait"
-        self.seances_label.setVisible(is_suivi_active and is_forfait)
-        self.seances_input.setVisible(is_suivi_active and is_forfait)
+    def load_settings(self):
+        conn = sqlite3.connect('anicomp.db')
+        conn.row_factory = sqlite3.Row
+        cursor = conn.cursor()
+        cursor.execute("SELECT accessible_mode FROM parametres WHERE id = 1")
+        settings = cursor.fetchone()
+        if settings:
+            self.accessible_checkbox.setChecked(bool(settings["accessible_mode"]))
+        conn.close()
 
-    def load_produits(self):
+    def save_settings(self):
         conn = sqlite3.connect('anicomp.db')
         cursor = conn.cursor()
-        cursor.execute("SELECT nom, prix_unitaire, type, est_suivi, nombre_seances FROM produits ORDER BY nom")
-        rows = cursor.fetchall()
-        self.produits_table.setRowCount(len(rows))
-        for i, row in enumerate(rows):
-            nom, prix, type_prod, est_suivi, nb_seances = row
-            self.produits_table.setItem(i, 0, QTableWidgetItem(nom))
-            self.produits_table.setItem(i, 1, QTableWidgetItem(f"{prix:.2f}"))
-            self.produits_table.setItem(i, 2, QTableWidgetItem(type_prod))
-            self.produits_table.setItem(i, 3, QTableWidgetItem("Oui" if est_suivi else "Non"))
-            self.produits_table.setItem(i, 4, QTableWidgetItem(str(nb_seances) if est_suivi and type_prod == 'Forfait' else "-"))
+        cursor.execute(
+            "UPDATE parametres SET accessible_mode = ? WHERE id = 1",
+            (1 if self.accessible_checkbox.isChecked() else 0,)
+        )
+        conn.commit()
         conn.close()
+        QMessageBox.information(self, "Succès", "Paramètres enregistrés.")
+
 
-    def show_add_form(self):
-        self.nom_input.clear()
-        self.prix_input.setValue(0)
-        self.type_input.setCurrentIndex(0)
-        self.description_input.clear()
-        self.suivi_checkbox.setChecked(False)
-        self.seances_input.setValue(0)
-        self.form_widget.show()
-
-    def save_produit(self):
-        nom = self.nom_input.text().strip()
-        prix = self.prix_input.value()
-        type_produit = self.type_input.currentText()
-        description = self.description_input.toPlainText()
-        est_suivi = 1 if self.suivi_checkbox.isChecked() else 0
-        nombre_seances = self.seances_input.value() if est_suivi and type_produit == "Forfait" else 0
-        if not nom or prix <= 0:
-            QMessageBox.warning(self, "Erreur", "Le nom et un prix valide sont obligatoires.")
-            return
+class DocumentsSettingsPage(QWidget):
+    def __init__(self):
+        super().__init__()
+        self.layout = QVBoxLayout(self)
+
+        form_layout = QFormLayout()
+        self.logo_input = QLineEdit()
+        browse_btn = QPushButton("Parcourir…")
+        browse_btn.clicked.connect(self.choose_logo)
+        logo_layout = QHBoxLayout()
+        logo_layout.addWidget(self.logo_input)
+        logo_layout.addWidget(browse_btn)
+        self.mentions_input = QTextEdit()
+
+        form_layout.addRow("Logo:", logo_layout)
+        form_layout.addRow("Mentions légales:", self.mentions_input)
+        self.layout.addLayout(form_layout)
+
+        save_button = QPushButton("Enregistrer")
+        save_button.clicked.connect(self.save_settings)
+        self.layout.addWidget(save_button)
+        self.layout.addStretch()
+
+        self.load_settings()
+
+    def choose_logo(self):
+        file_path, _ = QFileDialog.getOpenFileName(self, "Choisir un logo", "", "Images (*.png *.jpg *.bmp)")
+        if file_path:
+            self.logo_input.setText(file_path)
+
+    def load_settings(self):
+        conn = sqlite3.connect('anicomp.db')
+        conn.row_factory = sqlite3.Row
+        cursor = conn.cursor()
+        cursor.execute("SELECT logo_path, mentions_legales FROM parametres WHERE id = 1")
+        settings = cursor.fetchone()
+        if settings:
+            self.logo_input.setText(settings["logo_path"] or "")
+            self.mentions_input.setPlainText(settings["mentions_legales"] or "")
+        conn.close()
+
+    def save_settings(self):
         conn = sqlite3.connect('anicomp.db')
         cursor = conn.cursor()
-        cursor.execute("INSERT INTO produits (nom, prix_unitaire, type, description, est_suivi, nombre_seances) VALUES (?, ?, ?, ?, ?, ?)",
-                       (nom, prix, type_produit, description, est_suivi, nombre_seances))
+        cursor.execute(
+            "UPDATE parametres SET logo_path = ?, mentions_legales = ? WHERE id = 1",
+            (self.logo_input.text(), self.mentions_input.toPlainText())
+        )
         conn.commit()
         conn.close()
-        QMessageBox.information(self, "Succès", f"Le produit '{nom}' a été ajouté au catalogue.")
-        self.form_widget.hide()
-        self.load_produits()
+        QMessageBox.information(self, "Succès", "Paramètres enregistrés.")
+
 
 class SettingsPage(QWidget):
     def __init__(self):
         super().__init__()
         self.layout = QVBoxLayout(self)
         self.tabs = QTabWidget()
+        self.general_tab = GeneralSettingsPage()
         self.company_tab = CompanyInfoPage()
-        self.catalogue_tab = CataloguePage()
+        self.documents_tab = DocumentsSettingsPage()
+        self.tabs.addTab(self.general_tab, "Généraux")
         self.tabs.addTab(self.company_tab, "Mon Entreprise")
-        self.tabs.addTab(self.catalogue_tab, "Catalogue Produits & Services")
-        self.layout.addWidget(self.tabs)
+        self.tabs.addTab(self.documents_tab, "Devis & Factures")
+        self.layout.addWidget(self.tabs)
+
 
EOF
)
