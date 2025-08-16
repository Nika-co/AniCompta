import sqlite3

def setup_database():
    """Crée la base de données et toutes les tables nécessaires si elles n'existent pas."""
    conn = sqlite3.connect('anicomp.db')
    cursor = conn.cursor()
    
    cursor.execute("DROP TABLE IF EXISTS forfaits_clients")

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS clients (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT NOT NULL, prenom TEXT, email TEXT,
        telephone_1 TEXT, telephone_2 TEXT, adresse TEXT, complement_adresse TEXT,
        code_postal TEXT, ville TEXT, pays TEXT, contact_urgence_nom TEXT,
        contact_urgence_tel TEXT, notes_internes TEXT, raison_sociale TEXT,
        num_immatriculation TEXT, date_creation TEXT NOT NULL
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS animaux (
        id INTEGER PRIMARY KEY AUTOINCREMENT, client_id INTEGER NOT NULL, nom TEXT NOT NULL,
        espece TEXT, race TEXT, sexe TEXT, couleur_robe TEXT, date_naissance TEXT,
        sterilise TEXT, date_sterilisation TEXT, type_identification TEXT,
        numero_identification TEXT, poids REAL, ok_congeneres TEXT, notes_comportement TEXT,
        notes_alimentation TEXT, notes_sante TEXT,
        FOREIGN KEY (client_id) REFERENCES clients (id) ON DELETE CASCADE
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS produits (
        id INTEGER PRIMARY KEY AUTOINCREMENT, nom TEXT NOT NULL, description TEXT,
        prix_unitaire REAL NOT NULL, type TEXT NOT NULL, est_suivi INTEGER DEFAULT 0,
        nombre_seances INTEGER DEFAULT 0
    )''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS devis (
        id INTEGER PRIMARY KEY AUTOINCREMENT, client_id INTEGER NOT NULL, numero_devis TEXT NOT NULL,
        date_emission TEXT NOT NULL, total REAL NOT NULL, statut TEXT NOT NULL,
        FOREIGN KEY (client_id) REFERENCES clients (id)
    )''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS devis_lignes (
        id INTEGER PRIMARY KEY AUTOINCREMENT, devis_id INTEGER NOT NULL, description TEXT NOT NULL,
        quantite REAL NOT NULL, prix_unitaire REAL NOT NULL, est_suivi INTEGER DEFAULT 0,
        FOREIGN KEY (devis_id) REFERENCES devis (id) ON DELETE CASCADE
    )''')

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
        id INTEGER PRIMARY KEY, nom_entreprise TEXT, adresse TEXT, 
        telephone TEXT, email TEXT, siret TEXT
    )''')
    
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