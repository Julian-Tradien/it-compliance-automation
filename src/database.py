import sqlite3
import json
from datetime import datetime

def init_db():
    conn = sqlite3.connect('audit_history.db')
    c = conn.cursor()
    
    # 1. Tabelle für den Audit-Kopf
    c.execute('''CREATE TABLE IF NOT EXISTS audits
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  timestamp TEXT,
                  policy_name TEXT,
                  system_name TEXT)''')
    
    # 2. Tabelle für einzelne Ergebnisse 
    c.execute('''CREATE TABLE IF NOT EXISTS audit_findings
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  audit_id INTEGER,
                  control TEXT,
                  status TEXT,
                  finding TEXT,
                  recommendation TEXT,
                  FOREIGN KEY (audit_id) REFERENCES audits (id))''')
    
    conn.commit()
    conn.close()

def save_full_audit(policy_name, system_name, results):
    conn = sqlite3.connect('audit_history.db')
    c = conn.cursor()
    
    # Erst den Kopf speichern
    c.execute("INSERT INTO audits (timestamp, policy_name, system_name) VALUES (?, ?, ?)",
              (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), policy_name, system_name))
    
    audit_id = c.lastrowid # Die ID des gerade eingefügten Audits holen
    
    # Dann jedes einzelne Finding speichern
    for item in results:
        c.execute('''INSERT INTO audit_findings 
                     (audit_id, control, status, finding, recommendation) 
                     VALUES (?, ?, ?, ?, ?)''',
                  (audit_id, 
                   item.get('control'), 
                   item.get('status'), 
                   item.get('finding'), 
                   item.get('recommendation')))
    
    conn.commit()
    conn.close()

def get_all_audits():
    """Holt alle Audits für die Übersicht im Tab 2."""
    conn = sqlite3.connect('audit_history.db')
    c = conn.cursor()
    c.execute("SELECT id, timestamp, policy_name, system_name FROM audits ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def get_findings_for_audit(audit_id):
    """Holt alle Details zu einem spezifischen Audit."""
    conn = sqlite3.connect('audit_history.db')
    c = conn.cursor()
    c.execute("SELECT control, status, finding, recommendation FROM audit_findings WHERE audit_id = ?", (audit_id,))
    rows = c.fetchall()
    conn.close()
    return rows

def delete_audit(audit_id):
    """Löscht ein Audit und alle zugehörigen Findings aus der Datenbank."""
    conn = sqlite3.connect('audit_history.db')
    c = conn.cursor()
    try:
        # 1. Zuerst die abhängigen Findings löschen
        c.execute("DELETE FROM audit_findings WHERE audit_id = ?", (audit_id,))
        # 2. Dann das Audit-Hauptdokument löschen
        c.execute("DELETE FROM audits WHERE id = ?", (audit_id,))
        conn.commit()
    except Exception as e:
        print(f"Fehler beim Löschen: {e}")
        conn.rollback()
    finally:
        conn.close()