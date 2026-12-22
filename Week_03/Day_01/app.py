import json
from pathlib import Path
import streamlit as st
from pyvis.network import Network
import streamlit.components.v1 as components

from scraper import scrape_schemes
from graph_builder import sync_to_neo4j, load_networkx_from_neo4j
from rag_engine import retrieve_subgraph_context, answer_question

st.set_page_config(page_title="TNAU AgriEng KG-RAG", layout="wide")
st.title("TNAU Agricultural Engineering — KG-RAG Chatbot")

with st.sidebar:
    st.header("Pipeline Controls")
    if st.button("1. Scrape TNAU Page"):
        with st.spinner("Scraping..."):
            data = scrape_schemes()
        st.success(f"Saved {len(data)} schemes to schemes.json")

    if st.button("2. Sync to Neo4j AuraDB"):
        path = Path("schemes.json")
        if not path.exists():
            st.error("Run step 1 first.")
        else:
            schemes = json.loads(path.read_text(encoding="utf-8"))
            with st.spinner("Syncing to Neo4j..."):
                count = sync_to_neo4j(schemes)
            st.success(f"Merged {count} schemes into Neo4j.")

    if st.button("3. Refresh NetworkX Mirror"):
        with st.spinner("Loading graph from Neo4j..."):
            st.session_state["nx_graph"] = load_networkx_from_neo4j()
        st.success("NetworkX graph updated.")

if "nx_graph" not in st.session_state:
    try:
        st.session_state["nx_graph"] = load_networkx_from_neo4j()
    except Exception as exc:
        st.warning(f"Neo4j not connected yet: {exc}")
        st.session_state["nx_graph"] = None

if "messages" not in st.session_state:
    st.session_state["messages"] = []

col_chat, col_graph = st.columns([1.3, 1])

with col_chat:
    for msg in st.session_state["messages"]:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prompt = st.chat_input("Ask about TNAU agricultural engineering schemes, subsidies, or machinery...")
    if prompt:
        st.session_state["messages"].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        graph = st.session_state.get("nx_graph")
        if graph is None:
            reply = "Connect Neo4j AuraDB in the sidebar and click **Refresh NetworkX Mirror**."
            matched = []
        else:
            matched, used_fallback = retrieve_subgraph_context(graph, prompt)
            reply = answer_question(prompt, matched, used_fallback=used_fallback)

        st.session_state["messages"].append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)
        st.session_state["last_matches"] = matched

with col_graph:
    st.subheader("NetworkX Subgraph")
    graph = st.session_state.get("nx_graph")
    if graph and graph.number_of_nodes() > 0:
        st.caption(f"Nodes: {graph.number_of_nodes()} | Edges: {graph.number_of_edges()}")
        net = Network(height="460px", width="100%", directed=True)
        focus_nodes = {m["node"] for m in st.session_state.get("last_matches", [])}
        nodes_to_draw = list(focus_nodes) if focus_nodes else list(graph.nodes())[:35]
        for n in focus_nodes:
            if n in graph:
                nodes_to_draw.extend(list(graph.neighbors(n))[:6])
        nodes_to_draw = list(dict.fromkeys(nodes_to_draw))

        for n in nodes_to_draw:
            attrs = graph.nodes[n]
            net.add_node(n, label=str(attrs.get("title") or attrs.get("name") or n)[:40])
        for u, v, data in graph.edges(data=True):
            if u in nodes_to_draw and v in nodes_to_draw:
                net.add_edge(u, v, label=str(data.get("relation") or ""))

        html_path = "subgraph.html"
        net.write_html(html_path)
        components.html(Path(html_path).read_text(encoding="utf-8"), height=480, scrolling=True)
    else:
        st.info("No graph loaded yet.")