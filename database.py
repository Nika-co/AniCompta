diff --git a/database.py b/database.py
index 8e9d97893d117ac190d80e994a8f25afcf51784b..df3115ea71272bceee19fecd7488eca5a0e36064 100644
--- a/database.py
+++ b/database.py
@@ -49,44 +49,54 @@ def setup_database():
     cursor.execute('''
     CREATE TABLE IF NOT EXISTS factures (
         id INTEGER PRIMARY KEY AUTOINCREMENT, client_id INTEGER NOT NULL, numero_facture TEXT NOT NULL,
         date_emission TEXT NOT NULL, date_echeance TEXT, date_paiement TEXT, 
         total REAL NOT NULL, statut TEXT NOT NULL, devis_origine_id INTEGER,
         FOREIGN KEY (client_id) REFERENCES clients (id)
     )''')
     cursor.execute('''
     CREATE TABLE IF NOT EXISTS factures_lignes (
         id INTEGER PRIMARY KEY AUTOINCREMENT, facture_id INTEGER NOT NULL, description TEXT NOT NULL,
         quantite REAL NOT NULL, prix_unitaire REAL NOT NULL, est_suivi INTEGER DEFAULT 0,
         FOREIGN KEY (facture_id) REFERENCES factures (id) ON DELETE CASCADE
     )''')
 
     cursor.execute('''
     CREATE TABLE IF NOT EXISTS credits_clients (
         id INTEGER PRIMARY KEY AUTOINCREMENT, client_id INTEGER NOT NULL, produit_nom TEXT NOT NULL,
         facture_id INTEGER NOT NULL, type_credit TEXT NOT NULL, valeur_initiale REAL NOT NULL,
         valeur_restante REAL NOT NULL, date_achat TEXT NOT NULL,
         FOREIGN KEY (client_id) REFERENCES clients (id),
         FOREIGN KEY (facture_id) REFERENCES factures (id)
     )''')
     
     cursor.execute('''
     CREATE TABLE IF NOT EXISTS parametres (
-        id INTEGER PRIMARY KEY, nom_entreprise TEXT, adresse TEXT, 
-        telephone TEXT, email TEXT, siret TEXT
+        id INTEGER PRIMARY KEY, nom_entreprise TEXT, adresse TEXT,
+        telephone TEXT, email TEXT, siret TEXT,
+        logo_path TEXT, mentions_legales TEXT, accessible_mode INTEGER DEFAULT 0
     )''')
+
+    cursor.execute("PRAGMA table_info(parametres)")
+    cols = [info[1] for info in cursor.fetchall()]
+    if "logo_path" not in cols:
+        cursor.execute("ALTER TABLE parametres ADD COLUMN logo_path TEXT")
+    if "mentions_legales" not in cols:
+        cursor.execute("ALTER TABLE parametres ADD COLUMN mentions_legales TEXT")
+    if "accessible_mode" not in cols:
+        cursor.execute("ALTER TABLE parametres ADD COLUMN accessible_mode INTEGER DEFAULT 0")
     
     cursor.execute('''
     CREATE TABLE IF NOT EXISTS documents_clients (
         id INTEGER PRIMARY KEY AUTOINCREMENT,
         client_id INTEGER NOT NULL,
         nom_document TEXT NOT NULL,
         chemin_fichier TEXT NOT NULL,
         date_ajout TEXT NOT NULL,
         FOREIGN KEY (client_id) REFERENCES clients (id) ON DELETE CASCADE
     )''')
     
     cursor.execute("INSERT OR IGNORE INTO parametres (id) VALUES (1)")
     
     conn.commit()
     conn.close()
     print("Base de données initialisée.")
