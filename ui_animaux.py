diff --git a//dev/null b/ui_animaux.py
index 0000000000000000000000000000000000000000..c82c372bc4f108e05c2e2447472444405c34212b 100644
--- a//dev/null
+++ b/ui_animaux.py
@@ -0,0 +1,79 @@
+import sqlite3
+from PyQt6.QtWidgets import (
+    QWidget, QVBoxLayout, QLabel, QListWidget, QListWidgetItem,
+    QFrame, QHBoxLayout
+)
+from PyQt6.QtGui import QFont, QColor
+from PyQt6.QtCore import Qt
+from PyQt6.QtWidgets import QGraphicsDropShadowEffect
+
+
+class AnimalListCardWidget(QFrame):
+    def __init__(self, index, nom, espece, proprietaire):
+        super().__init__()
+        self.setFrameShape(QFrame.Shape.StyledPanel)
+        self.setLineWidth(1)
+        self.setMinimumHeight(70)
+
+        main_layout = QHBoxLayout(self)
+        main_layout.setSpacing(15)
+        index_label = QLabel(str(index))
+        index_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
+
+        info_layout = QVBoxLayout()
+        nom_label = QLabel(f"{nom} ({espece})")
+        nom_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
+        proprietaire_label = QLabel(f"👤 {proprietaire}")
+        info_layout.addWidget(nom_label)
+        info_layout.addWidget(proprietaire_label)
+
+        main_layout.addWidget(index_label)
+        main_layout.addLayout(info_layout)
+        main_layout.addStretch()
+
+        self.setStyleSheet(
+            """
+            QFrame { border: 1px solid #444; border-radius: 8px; background-color: #2b2b2b; padding: 12px; }
+            QFrame:hover { background-color: #323232; }
+            """
+        )
+
+        shadow = QGraphicsDropShadowEffect(self)
+        shadow.setBlurRadius(10)
+        shadow.setOffset(0, 0)
+        shadow.setColor(QColor(0, 0, 0, 160))
+        self.setGraphicsEffect(shadow)
+
+
+class AnimalsPage(QWidget):
+    def __init__(self):
+        super().__init__()
+        layout = QVBoxLayout(self)
+        title = QLabel("Liste des Animaux")
+        title.setObjectName("pageTitle")
+        layout.addWidget(title)
+
+        self.list_widget = QListWidget()
+        self.list_widget.setStyleSheet("QListWidget { border: none; background-color: #f2f2f2; }")
+        layout.addWidget(self.list_widget)
+
+        self.load_animaux()
+
+    def load_animaux(self):
+        self.list_widget.clear()
+        conn = sqlite3.connect('anicomp.db')
+        cursor = conn.cursor()
+        cursor.execute("""
+            SELECT a.nom, a.espece, c.nom, c.prenom
+            FROM animaux a JOIN clients c ON a.client_id = c.id
+            ORDER BY a.nom
+        """)
+        rows = cursor.fetchall()
+        for idx, (nom, espece, c_nom, c_prenom) in enumerate(rows, start=1):
+            card = AnimalListCardWidget(idx, nom, espece, f"{c_nom} {c_prenom}")
+            list_item = QListWidgetItem(self.list_widget)
+            list_item.setSizeHint(card.sizeHint())
+            self.list_widget.addItem(list_item)
+            self.list_widget.setItemWidget(list_item, card)
+        conn.close()
+
