import streamlit as st
import json
from src.parser import extract_text_from_pdf
from src.analyzer import ComplianceAnalyzer

st.set_page_config(page_title="IT Compliance AI", page_icon="🛡️")

st.title("AI IT-Compliance Checker")
st.markdown("Prüfung technischer Snapshots gegen Richtlinien (Lokal via Ollama)")

# Sidebar für Uploads
with st.sidebar:
    st.header("Upload Bereich")
    policy_file = st.file_uploader("Richtlinie (PDF)", type="pdf")
    config_file = st.file_uploader("System-Konfiguration (JSON)", type="json")

if policy_file and config_file:
    if st.button("Analyse starten"):
        with st.spinner("KI analysiert die Dokumente lokal..."):
            # 1. Temporäres Speichern & Parsen
            with open("temp_policy.pdf", "wb") as f:
                f.write(policy_file.getbuffer())
            
            policy_text = extract_text_from_pdf("temp_policy.pdf")
            config_data = json.load(config_file)
            
            # 2. Analyse
            analyzer = ComplianceAnalyzer()
            raw_result = analyzer.analyze(policy_text, config_data)
            
            try:
                # Versuche das KI-Ergebnis als Liste zu laden
                results = json.loads(raw_result)
                
                # 3. Darstellung
                for item in results:
                    color = "green" if item['status'] == "COMPLIANT" else "red"
                    with st.expander(f"[{item['status']}] {item['control']}"):
                        st.markdown(f"**Befund:** {item['finding']}")
                        st.markdown(f"**Empfehlung:** : {color}[{item['recommendation']}]")
                
                st.success("Analyse abgeschlossen.")
            except:
                st.error("KI-Antwort konnte nicht als JSON verarbeitet werden. Rohdaten:")
                st.code(raw_result)
else:
    st.info("Bitte lade eine Richtlinie und einen Snapshot hoch, um zu beginnen.")