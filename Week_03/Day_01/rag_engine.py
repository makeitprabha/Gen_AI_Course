import os
import re
import networkx as nx
from openai import OpenAI


def retrieve_subgraph_context(
    graph: nx.MultiDiGraph,
    question: str,
    top_k: int = 5,
    fallback_all: bool = True,
) -> tuple[list[dict], bool]:
    tokens = {
        re.sub(r"[^a-z0-9_-]", "", w.lower())
        for w in question.split()
    }
    q_tokens = {t for t in tokens if len(t) > 2}

    scored: list[tuple[int, str, dict]] = []
    all_schemes: list[tuple[str, dict]] = []

    for node, attrs in graph.nodes(data=True):
        if attrs.get("label") != "Scheme":
            continue
        all_schemes.append((node, attrs))

        title = str(attrs.get("title") or "")
        desc = str(attrs.get("description") or "")
        neighbors = [str(graph.nodes[nbr].get("name") or nbr) for nbr in graph.neighbors(node)]
        relations = [
            str(edata.get("relation") or "")
            for _, _, edata in graph.out_edges(node, data=True)
        ]
        haystack = f"{node} {title} {desc} {' '.join(neighbors)} {' '.join(relations)}".lower()

        score = sum(1 for tok in q_tokens if tok in haystack)
        if score > 0:
            scored.append((score, node, attrs))

    scored.sort(key=lambda x: x[0], reverse=True)
    used_fallback = False

    if scored:
        chosen = scored[:top_k]
    elif fallback_all and all_schemes:
        chosen = [(0, n, a) for n, a in all_schemes[:top_k]]
        used_fallback = True
    else:
        chosen = []

    results: list[dict] = []
    for score, node, attrs in chosen:
        topics = [
            str(graph.nodes[nbr].get("name"))
            for nbr in graph.neighbors(node)
            if graph.nodes[nbr].get("label") == "Topic"
        ]
        results.append(
            {
                "node": node,
                "score": score,
                "title": str(attrs.get("title") or node),
                "description": str(attrs.get("description") or "")[:800],
                "url": str(attrs.get("url") or ""),
                "topics": topics,
            }
        )
    return results, used_fallback


def answer_question(question: str, context_items: list[dict], used_fallback: bool = False) -> str:
    if not context_items:
        return "No schemes are present in the graph yet. Run Scrape, Sync to Neo4j AuraDB, and Refresh NetworkX Mirror."

    formatted_ctx = "\n\n".join(
        f"[{i+1}] {c['title']} (Topics: {', '.join(c['topics']) or 'general'})\n"
        f"URL: {c['url']}\n"
        f"Details: {c['description'] or 'No description stored.'}"
        for i, c in enumerate(context_items)
    )

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    prefix = (
        "_No exact keyword match found; showing closest available graph schemes._\n\n"
        if used_fallback
        else ""
    )

    if not api_key:
        return prefix + "Graph matches (set `OPENAI_API_KEY` for synthesized answers):\n\n" + formatted_ctx

    client = OpenAI(api_key=api_key)
    resp = client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.2,
        messages=[
            {
                "role": "system",
                "content": (
                    "Answer strictly from the provided TNAU agricultural engineering knowledge-graph context. "
                    "Cite [n] and include URLs. If the context does not contain the exact answer, say so clearly."
                ),
            },
            {
                "role": "user",
                "content": f"Question: {question}\n\nFallback mode: {used_fallback}\n\nContext:\n{formatted_ctx}",
            },
        ],
    )
    return prefix + (resp.choices[0].message.content or "")