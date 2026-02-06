import streamlit as st
import json
import logging
from src.parser import extract_text_from_pdf
from src.analyzer import ComplianceAnalyzer
from src.database import init_db, save_full_audit, get_all_audits, get_findings_for_audit, delete_audit
from src.reporter import create_pdf

# Logging Setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger(__name__)

# Datenbank initialisieren
init_db()

st.set_page_config(page_title="IT Compliance AI", page_icon="🛡️", layout="wide")

st.title("🛡️ AI IT-Compliance Checker")
st.markdown("Prüfung technischer Snapshots gegen Richtlinien (Lokal via Ollama)")

# --- SIDEBAR KONFIGURATION ---
with st.sidebar:
    st.header("⚙️ Konfiguration")
    
    # 1. Richtlinie (Soll)
    st.subheader("1. Richtlinie wählen")
    policy_option = st.selectbox("Quelle:", ["Eigener Upload", "Beispiel: ISO 27001 Auszug", "Beispiel: Multicloudrichtlinie"])
    
    policy_path = None
    if policy_option == "Eigener Upload":
        policy_file = st.file_uploader("PDF hochladen", type="pdf")
        if policy_file:
            policy_path = "temp_policy.pdf"
            with open(policy_path, "wb") as f:
                f.write(policy_file.getbuffer())
    elif policy_option == "Beispiel: ISO 27001 Auszug":
        policy_path = "data/policies/IT-Sicherheitsrichtlinie_V1.pdf"
    else:
        policy_path = "data/policies/Unternehmensrichtlinie_Multicloud.pdf"

    # 2. Snapshot (Ist)
    st.subheader("2. System-Snapshot wählen")
    snapshot_option = st.selectbox("Quelle:", ["Eigener Upload", "Beispiel: Webserver Config", "Customer-Portal-Prod"])
    
    config_data = None
    if snapshot_option == "Eigener Upload":
        config_file = st.file_uploader("JSON hochladen", type="json")
        if config_file:
            config_data = json.load(config_file)
    elif snapshot_option == "Beispiel: Webserver Config":
        with open("data/snapshots/system_audit_01.json", "r") as f:
            config_data = json.load(f)
    else:
        with open("data/snapshots/system_audit_02.json", "r") as f:
            config_data = json.load(f)

# --- HAUPTBEREICH ---
tab1, tab2 = st.tabs(["🚀 Analyse-Tool", "📜 Audit-Historie"])

with tab1:
    if st.button("Audit-Analyse starten", type="primary"):
        if policy_path and config_data:
            with st.spinner("🔍 Lokale KI analysiert Daten..."):
                try:
                    # Text-Extraktion
                    policy_text = extract_text_from_pdf(policy_path)
                    if not policy_text:
                        st.error("Richtlinie konnte nicht gelesen werden.")
                        st.stop()

                    # KI-Analyse (Gibt bereits Liste von Dicts zurück)
                    analyzer = ComplianceAnalyzer()
                    results = analyzer.analyze(policy_text, config_data)
                    
                    # Speichern
                    system_name = config_data.get("system_name", "Unbekannt")
                    save_full_audit(policy_option, system_name, results)
                    
                    # Anzeige
                    st.success(f"Audit für '{system_name}' erfolgreich abgeschlossen!")
                    
                    for item in results:
                        is_compliant = item['status'] == "COMPLIANT"
                        status_display = ":green[✔ COMPLIANT]" if is_compliant else ":red[✘ NON_COMPLIANT]"
                        
                        with st.expander(f"{status_display} - **{item['control']}**", expanded=not is_compliant):
                            st.markdown(f"**Befund:** {item['finding']}")
                            st.markdown(f"**Empfehlung:** {item['recommendation']}")
                    
                    # PDF Export
                    last_audit = get_all_audits()[0] 
                    findings_for_pdf = get_findings_for_audit(last_audit[0])
                    pdf_bytes = create_pdf(last_audit, findings_for_pdf)
                    
                    st.download_button(
                        label="📥 Audit-Bericht (PDF) herunterladen",
                        data=pdf_bytes,
                        file_name=f"Audit_{system_name}.pdf",
                        mime="application/pdf"
                    )

                except Exception as e:
                    logger.error(f"Fehler im Analyse-Prozess: {e}")
                    st.error(f"Ein technischer Fehler ist aufgetreten: {e}")
        else:
            st.warning("⚠️ Bitte Richtlinie und Snapshot vollständig angeben.")

with tab2:
    st.header("📜 Historische Audit-Berichte")
    history = get_all_audits()
    
    if not history:
        st.info("Keine gespeicherten Audits gefunden.")
    else:
        # Audit-Auswahl
        audit_options = {f"ID: {a[0]} | {a[1]} | {a[3]}": a for a in history}
        selected_label = st.selectbox("Audit auswählen:", options=list(audit_options.keys()))
        selected_audit = audit_options[selected_label]
        
        findings = get_findings_for_audit(selected_audit[0])
        
        # Statistische Kurzübersicht
        compl = sum(1 for f in findings if f[1] == "COMPLIANT")
        st.write(f"**Statistik:** {compl} von {len(findings)} Anforderungen erfüllt.")
        
        # PDF Export für Historie
        pdf_bytes_hist = create_pdf(selected_audit, findings)
        col1, col2 = st.columns([1, 4])
        with col1:
            st.download_button("📥 PDF Export", data=pdf_bytes_hist, 
                               file_name=f"Audit_History_{selected_audit[0]}.pdf", 
                               key=f"hist_{selected_audit[0]}")
        with col2:
            if st.button(f"🗑️ Audit {selected_audit[0]} löschen"):
                delete_audit(selected_audit[0])
                st.rerun()

        st.divider()
        for f in findings:
            status_icon = "✅" if f[1] == "COMPLIANT" else "❌"
            with st.expander(f"{status_icon} {f[0]}"):
                st.write(f"**Befund:** {f[2]}")
                st.info(f"**Empfehlung:** {f[3]}")