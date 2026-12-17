import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from triage.domain import LEVELS, TEAMS
from triage.inference import classify

st.set_page_config(page_title="Central • Triagem", layout="wide")
st.caption("CENTRAL DE SUPORTE   /   MODELO 1.0.0   /   DADOS SINTÉTICOS")
st.title("Triagem de chamados")
single, batch, history, report = st.tabs(["Novo chamado", "Lote CSV", "Histórico", "Desempenho"])
records = st.session_state.setdefault("records", [])


def export(rows: list, key: str) -> None:
    frame = pd.DataFrame(rows).rename(columns=dict(title="Título", description="Descrição",
        category="Categoria", department="Equipe", confidence="Confiança", review="Revisar",
        version="Versão", priority="Prioridade", impact="Impacto", urgency="Urgência"))
    st.dataframe(frame, hide_index=True)
    safe = frame.map(lambda v: "'"+v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v)
    st.download_button("Baixar resultados", safe.to_csv(index=False).encode("utf-8-sig"),
                       "triagem.csv", key=key)


with single:
    with st.form("ticket"):
        title = st.text_input("Título", max_chars=160)
        description = st.text_area("Descrição", max_chars=5000)
        a, b = st.columns(2)
        impact = a.selectbox("Impacto", LEVELS)
        urgency = b.selectbox("Urgência", LEVELS)
        submit = st.form_submit_button("Classificar", type="primary")
    if submit and title.strip() and description.strip():
        result = classify(title, description, impact, urgency)
        records.append(dict(title=title, description=description, impact=impact, urgency=urgency, **result))
        st.subheader(result["category"])
        a, b = st.columns(2)
        a.metric("Confiança", f"{result['confidence']:.1%}", border=True)
        b.metric("Prioridade", result["priority"], border=True)
        if result["review"]:
            st.warning("Revisão manual antes do envio. Equipe sugerida • "+result["department"])
        else:
            st.success("Encaminhar para "+result["department"])
    elif submit:
        st.info("Informe título e descrição.")
with batch:
    file = st.file_uploader("CSV UTF-8 com title, description, impact, urgency • até 2.000 linhas", type="csv")
    if file and st.button("Processar"):
        try:
            with st.spinner("Classificando lote…"):
                rows = pd.read_csv(file, nrows=2001, dtype=str, keep_default_na=False)
                rows = rows[["title", "description", "impact", "urgency"]].to_dict("records")
                if not 0 < len(rows) <= 2000 or any(not r["title"].strip() or not r["description"].strip() for r in rows):
                    raise ValueError
                processed = [dict(r, **classify(**r)) for r in rows]
                records.extend(processed)
                st.session_state["last"] = processed
        except (ValueError, KeyError, UnicodeError):
            st.error("Confira colunas, quantidade, textos e níveis Baixo, Médio ou Alto.")
    if "last" in st.session_state:
        export(st.session_state.last, "batch")
with history:
    if records:
        export(records, "history")
    else:
        st.info("As classificações desta sessão aparecerão aqui.")
with report:
    metrics = json.loads(Path("triage/metrics.json").read_text())
    test = metrics["test"]
    st.subheader("Teste reservado • "+metrics["algorithm"])
    for card, label, key in zip(st.columns(3), ["Acurácia", "F1 macro", "Recall"], ["accuracy", "f1", "recall"]):
        card.metric(label, f"{test[key]:.2%}", border=True)
    st.plotly_chart(px.bar(pd.DataFrame(metrics["comparison"]).T, y="f1",
                           title="F1 macro na validação", color_discrete_sequence=["#00796b"]))
    st.plotly_chart(px.imshow(test["matrix"], x=list(TEAMS), y=list(TEAMS), text_auto=True,
                              labels=dict(x="Prevista", y="Real"), color_continuous_scale="Teal"))
