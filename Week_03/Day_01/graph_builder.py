import os
import networkx as nx
from dotenv import load_dotenv
import certifi
load_dotenv()

os.environ["SSL_CERT_FILE"] = certifi.where()

from neo4j import GraphDatabase

SOURCE_URL = "https://agritech.tnau.ac.in/agricultural_engineering/agriengg_govt_schemes.html"


def get_neo4j_driver():
    uri = os.environ["NEO4J_URI"]
    user = os.environ["NEO4J_USERNAME"]
    password = os.environ["NEO4J_PASSWORD"]

    print("URI:", uri)
    print("Username:", user)
    print("Password configured:", bool(password))

    driver = GraphDatabase.driver(uri, auth=(user, password))
    driver.verify_connectivity()
    return driver


def get_database_name() -> str:
    return os.getenv("NEO4J_DATABASE", "neo4j").strip() or "neo4j"


def sync_to_neo4j(schemes: list[dict], driver=None) -> int:
    owns_driver = driver is None
    driver = driver or get_neo4j_driver()
    db_name = get_database_name()

    cypher = """
    MERGE (src:SourcePage {url: $source_url})
      ON CREATE SET src.name = "TNAU AgriTech - Agricultural Engineering Schemes"
    MERGE (cat:Category {name: "Agricultural Engineering"})
    MERGE (s:Scheme {id: $id})
      SET s.title = $title,
          s.description = $description,
          s.url = $url
    MERGE (s)-[:BELONGS_TO]->(cat)
    MERGE (s)-[:HAS_SOURCE]->(src)
    FOREACH (t IN $topics |
      MERGE (topic:Topic {name: t})
      MERGE (s)-[:MENTIONS]->(topic)
    )
    """

    try:
        with driver.session(database=db_name) as session:
            for item in schemes:
                session.run(
                    cypher,
                    id=str(item.get("id", "")),
                    title=str(item.get("title", "")),
                    description=str(item.get("description", "")),
                    url=str(item.get("url", SOURCE_URL)),
                    topics=item.get("topics") or ["general"],
                    source_url=SOURCE_URL,
                )
        return len(schemes)
    finally:
        if owns_driver:
            driver.close()


def load_networkx_from_neo4j(driver=None) -> nx.MultiDiGraph:
    owns_driver = driver is None
    driver = driver or get_neo4j_driver()
    db_name = get_database_name()
    graph = nx.MultiDiGraph()

    query = """
    MATCH (s:Scheme)-[r]->(n)
    RETURN s.id AS sid,
           coalesce(s.title, s.id, "Untitled Scheme") AS stitle,
           coalesce(s.description, "") AS sdesc,
           coalesce(s.url, "") AS surl,
           type(r) AS rel,
           coalesce(labels(n)[0], "Node") AS nlabel,
           coalesce(n.name, n.url, n.id, "unknown") AS nkey
    """
    try:
        with driver.session(database=db_name) as session:
            rows = list(session.run(query))
            for row in rows:
                s_node = f"Scheme:{row['sid']}"
                t_node = f"{row['nlabel']}:{row['nkey']}"
                graph.add_node(
                    s_node,
                    label="Scheme",
                    title=row["stitle"],
                    description=row["sdesc"],
                    url=row["surl"],
                )
                graph.add_node(t_node, label=row["nlabel"], name=row["nkey"])
                graph.add_edge(s_node, t_node, relation=row["rel"])
        return graph
    finally:
        if owns_driver:
            driver.close()
