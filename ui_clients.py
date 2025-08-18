 (cd "$(git rev-parse --show-toplevel)" && git apply --3way <<'EOF' 
diff --git a/ui_clients.py b/ui_clients.py
index 875f5432cd16b90e37afd44411b4e57111e4bc48..460b9240f00e7ca1fd780e0d49230beb45075b6a 100644
--- a/ui_clients.py
+++ b/ui_clients.py
@@ -33,94 +33,106 @@ class DocumentCardWidget(QFrame):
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
-    def __init__(self, nom, prenom, email, telephone):
+    def __init__(self, index, nom, prenom, email, telephone):
         super().__init__()
         self.setFrameShape(QFrame.Shape.StyledPanel)
         self.setLineWidth(1)
-        
+        self.setMinimumHeight(70)
+
         self.nom = nom
         self.prenom = prenom
         self.email = email or ""
         self.telephone = telephone or ""
 
-        main_layout = QVBoxLayout(self)
-        nom_label = QLabel(f"<b>{self.nom.upper()} {self.prenom}</b>")
-        nom_label.setFont(QFont("Segoe UI", 11))
-        email_label = QLabel(self.email)
-        tel_label = QLabel(self.telephone)
-        
-        main_layout.addWidget(nom_label)
-        main_layout.addWidget(email_label)
-        main_layout.addWidget(tel_label)
-        
+        main_layout = QHBoxLayout(self)
+        main_layout.setSpacing(15)
+        index_label = QLabel(str(index))
+        index_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
+        info_layout = QVBoxLayout()
+        nom_label = QLabel(f"{self.nom.upper()} {self.prenom}")
+        nom_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
+        contact_layout = QHBoxLayout()
+        email_label = QLabel(f"📧 {self.email}")
+        tel_label = QLabel(f"📞 {self.telephone}")
+        contact_layout.addWidget(email_label)
+        contact_layout.addSpacing(10)
+        contact_layout.addWidget(tel_label)
+
+        info_layout.addWidget(nom_label)
+        info_layout.addLayout(contact_layout)
+
+        main_layout.addWidget(index_label)
+        main_layout.addLayout(info_layout)
+        main_layout.addStretch()
+
         self.setStyleSheet("""
-            QFrame { border: 1px solid #444; border-radius: 6px; background-color: #2b2b2b; padding: 8px; }
+            QFrame { border: 1px solid #444; border-radius: 8px; background-color: #2b2b2b; padding: 12px; }
             QFrame:hover { background-color: #323232; }
         """)
 
         shadow = QGraphicsDropShadowEffect(self)
-        shadow.setBlurRadius(8)
+        shadow.setBlurRadius(10)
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
-        self.setMinimumSize(800, 500)
+        self.setMinimumSize(900, 600)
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
diff --git a/ui_clients.py b/ui_clients.py
index 875f5432cd16b90e37afd44411b4e57111e4bc48..460b9240f00e7ca1fd780e0d49230beb45075b6a 100644
--- a/ui_clients.py
+++ b/ui_clients.py
@@ -281,51 +293,51 @@ class AddAnimalDialog(QDialog):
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
-        self.setMinimumSize(800, 500)
+        self.setMinimumSize(900, 600)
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
diff --git a/ui_clients.py b/ui_clients.py
index 875f5432cd16b90e37afd44411b4e57111e4bc48..460b9240f00e7ca1fd780e0d49230beb45075b6a 100644
--- a/ui_clients.py
+++ b/ui_clients.py
@@ -785,53 +797,53 @@ class ClientsListWidget(QWidget):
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
-        for row_data in rows:
+        for idx, row_data in enumerate(rows, start=1):
             client_id, nom, prenom, email, tel = row_data
-            card = ClientListCardWidget(nom, prenom, email, tel)
+            card = ClientListCardWidget(idx, nom, prenom, email, tel)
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
 
EOF
)
