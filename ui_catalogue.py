 (cd "$(git rev-parse --show-toplevel)" && git apply --3way <<'EOF' 
diff --git a/ui_catalogue.py b/ui_catalogue.py
index 0070f6fef602eec9c78d110d5a11cd1f2b9c90a9..c16b7a72512664abfa207ebe553d20f89ab470f4 100644
--- a/ui_catalogue.py
+++ b/ui_catalogue.py
@@ -1,105 +1,98 @@
 import sqlite3
 from PyQt6.QtWidgets import (
     QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
     QTableWidget, QTableWidgetItem, QHeaderView, QInputDialog
 )
 from PyQt6.QtCore import Qt
 
 class CataloguePage(QWidget):
     """Page simple pour gérer le catalogue de services."""
     def __init__(self):
         super().__init__()
         layout = QVBoxLayout(self)
         title = QLabel("Catalogue de Services")
         title.setObjectName("pageTitle")
         layout.addWidget(title)
 
         self.tables = {}
         tables_layout = QHBoxLayout()
 
-        for type_name in ["Cours", "Forfait", "Option"]:
+        for type_name in ["Cours", "Option"]:
             column_widget = QWidget()
             column_layout = QVBoxLayout(column_widget)
 
             header = QLabel(type_name)
             header.setAlignment(Qt.AlignmentFlag.AlignCenter)
             column_layout.addWidget(header)
 
             table = QTableWidget()
             table.setColumnCount(2)
             table.setHorizontalHeaderLabels(["Nom", "Prix (€)"])
             table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
             table.setAlternatingRowColors(True)
             table.setStyleSheet("alternate-background-color: #f5f5f5;")
             column_layout.addWidget(table)
 
             buttons_row = QHBoxLayout()
             add_btn = QPushButton("Ajouter")
             add_btn.clicked.connect(lambda checked, t=type_name: self.add_product(t))
             del_btn = QPushButton("Supprimer")
             del_btn.clicked.connect(lambda checked, t=type_name: self.delete_product(t))
             buttons_row.addWidget(add_btn)
             buttons_row.addWidget(del_btn)
             column_layout.addLayout(buttons_row)
 
             tables_layout.addWidget(column_widget)
             self.tables[type_name] = table
 
         layout.addLayout(tables_layout)
         self.load_products()
 
     def load_products(self):
         conn = sqlite3.connect('anicomp.db')
         cursor = conn.cursor()
-        cursor.execute("SELECT nom, prix_unitaire, type FROM produits ORDER BY nom")
+        cursor.execute("SELECT nom, prix_unitaire, type FROM produits WHERE type != 'Forfait' ORDER BY nom")
         rows = cursor.fetchall()
         for table in self.tables.values():
             table.setRowCount(0)
         for nom, prix, type_prod in rows:
             if type_prod in self.tables:
                 table = self.tables[type_prod]
                 row = table.rowCount()
                 table.insertRow(row)
                 table.setItem(row, 0, QTableWidgetItem(nom))
                 table.setItem(row, 1, QTableWidgetItem(f"{prix:.2f}"))
         conn.close()
 
     def add_product(self, type_prod):
         nom, ok = QInputDialog.getText(self, "Nouveau produit", "Nom :")
         if not ok or not nom:
             return
         prix, ok = QInputDialog.getDouble(self, "Nouveau produit", "Prix (€):", decimals=2)
         if not ok:
             return
-        est_suivi = 0
-        nombre_seances = 0
-        if type_prod == "Forfait":
-            nombre_seances, ok = QInputDialog.getInt(self, "Forfait", "Nombre de séances :", 1, 1)
-            if not ok:
-                return
-            est_suivi = 1
         conn = sqlite3.connect('anicomp.db')
         cursor = conn.cursor()
         cursor.execute(
-            "INSERT INTO produits (nom, prix_unitaire, type, est_suivi, nombre_seances) VALUES (?, ?, ?, ?, ?)",
-            (nom, prix, type_prod, est_suivi, nombre_seances)
+            "INSERT INTO produits (nom, prix_unitaire, type, est_suivi, nombre_seances) VALUES (?, ?, ?, 0, 0)",
+            (nom, prix, type_prod)
         )
         conn.commit()
         conn.close()
         self.load_products()
 
     def delete_product(self, type_prod):
         table = self.tables[type_prod]
         row = table.currentRow()
         if row < 0:
             return
         nom_item = table.item(row, 0)
         if not nom_item:
             return
         nom = nom_item.text()
         conn = sqlite3.connect('anicomp.db')
         cursor = conn.cursor()
         cursor.execute("DELETE FROM produits WHERE nom = ? AND type = ?", (nom, type_prod))
         conn.commit()
         conn.close()
         self.load_products()
 
EOF
)
