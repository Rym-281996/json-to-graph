
import json
import os
import uuid
from neo4j import GraphDatabase

# # === Connexion Neo4j ===
# NEO4J_URI = "bolt://localhost:7687"
# NEO4J_USER = "neo4j"
# NEO4J_PASSWORD = "Azerty@123456789"
# driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

# === Connexion Neo4j ===
NEO4J_URI = "neo4j+ssc://5815b633.databases.neo4j.io"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "RGeMZil0j9R9-eL27J7EfC-46fj5zXZfbeGTDq5TVy4"  # ← Mets ici ton vrai mot de passe Aura
driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))


def sanitize_label(name):
    return ''.join(e for e in name.title() if e.isalnum())

def generate_id():
    return str(uuid.uuid4())

# def create_node(tx, label, properties, key="id"):
#     props = {k: v for k, v in properties.items() if v is not None}
#     if key not in props:
#         props[key] = generate_id()
#     merge_clause = f"MERGE (n:{sanitize_label(label)} {{{key}: ${key}}})"
#     set_clause = ", ".join([f"n.{k} = ${k}" for k in props])
#     query = f"{merge_clause} SET {set_clause}"
#     tx.run(query, **props)
#     return props[key]
def create_node(tx, label, properties, key="id"):
    props = {k: v for k, v in properties.items() if v is not None}
    if key not in props:
        props[key] = generate_id()
    node_id = generate_id()
    props["id"] = node_id  # Assure que chaque noeud a un ID unique (utilisé pour relation)

    merge_clause = f"MERGE (n:{sanitize_label(label)} {{{key}: ${key}}})"
    set_clause = ", ".join([f"n.{k} = ${k}" for k in props])
    query = f"{merge_clause} SET {set_clause}"
    tx.run(query, **props)
    return node_id

def create_relation(tx, from_id, to_id, from_label, to_label, rel_label):
    query = f"""
    MATCH (a:{sanitize_label(from_label)} {{id: $from_id}})
    MATCH (b:{sanitize_label(to_label)} {{id: $to_id}})
    MERGE (a)-[:{sanitize_label(rel_label)}]->(b)
    """
    tx.run(query, from_id=from_id, to_id=to_id)

# def insert_from_json(tx, data):
#     context = data.get("context", {})
#     industry = context.get("industry", "Unknown Industry")
#     capability = context.get("capability", "Unknown Capability")
#     metadata = data.get("metadata", {})
#     title = metadata.get("title", "Untitled")

#     industry_id = create_node(tx, "Industry", {"name": industry}, key="name")
#     cap_id = create_node(tx, "Capability", {"name": capability}, key="name")
#     create_relation(tx, industry_id, cap_id, "Industry", "Capability", "HAS_CAPABILITY")

#     title_id = create_node(tx, "Title", {"name": title}, key="name")
#     create_relation(tx, cap_id, title_id, "Capability", "Title", "HAS_TITLE")

#     # Metadata, Context, Insights
#     for section in ["metadata", "context", "insights"]:
#         content = data.get(section)
#         if content:
#             section_id = create_node(
#                 tx,
#                 section.capitalize(),
#                 {"content": json.dumps(content, ensure_ascii=False)},
#                 key="content"
#             )
#             create_relation(tx, title_id, section_id, "Title", section.capitalize(), f"HAS_{section.upper()}")

#     # === Analysis
#     analysis = data.get("analysis", {})
#     if analysis:
#         analysis_id = create_node(tx, "Analysis", {"content": json.dumps(analysis, ensure_ascii=False)}, key="content")
#         create_relation(tx, title_id, analysis_id, "Title", "Analysis", "HAS_ANALYSIS")

#         # Challenges
#         for challenge in analysis.get("challenges", []):
#             label = challenge.get("label")
#             if label:
#                 ch_id = create_node(tx, "Challenge", {
#                     "label": label,
#                     "description": challenge.get("description", "")
#                 }, key="label")
#                 create_relation(tx, analysis_id, ch_id, "Analysis", "Challenge", "HAS_CHALLENGE")

#         # Risks
#         for risk in analysis.get("risks", []):
#             r_type = risk.get("type")
#             name = risk.get("name")
#             if r_type and name:
#                 unique_key = f"{r_type}:{name}"
#                 risk_id = create_node(tx, "Risk", {
#                     "type": r_type,
#                     "name": name,
#                     "impact": risk.get("impact", ""),
#                     "uid": unique_key
#                 }, key="uid")
#                 create_relation(tx, analysis_id, risk_id, "Analysis", "Risk", "HAS_RISK")

#     # === Strategies
#     strategies = data.get("strategies", {})
#     if strategies:
#         strategies_id = create_node(tx, "Strategies", {"content": json.dumps(strategies, ensure_ascii=False)}, key="content")
#         create_relation(tx, title_id, strategies_id, "Title", "Strategies", "HAS_STRATEGIES")

#         # Initiatives
#         for initiative in strategies.get("initiatives", []):
#             name = initiative.get("name")
#             if name:
#                 ini_id = create_node(tx, "Initiative", {
#                     "name": name,
#                     "goal": initiative.get("goal", ""),
#                     "actions": json.dumps(initiative.get("actions", []), ensure_ascii=False)
#                 }, key="name")
#                 create_relation(tx, strategies_id, ini_id, "Strategies", "Initiative", "HAS_INITIATIVE")

#     # === Frameworks
#     for framework in strategies.get("frameworks", []):
#         fname = framework.get("name")
#         if fname:
#             f_id = create_node(tx, "Framework", {
#                 "name": fname,
#                 "components": json.dumps(framework.get("components", []), ensure_ascii=False)
#             }, key="name")
#             create_relation(tx, title_id, f_id, "Title", "Framework", "HAS_FRAMEWORK")




def insert_from_json(tx, data):
    # === Industry / Capability
    context = data.get("context", {})
    industry_name = context.get("industry", "Unknown Industry")
    capability_name = context.get("capability", "Unknown Capability")

    industry_id = create_node(tx, "Industry", {"name": industry_name}, key="name")
    capability_id = create_node(tx, "Capability", {"name": capability_name}, key="name")
    create_relation(tx, industry_id, capability_id, "Industry", "Capability", "HAS_CAPABILITY")

    # === Title
    metadata = data.get("metadata", {})
    title_name = metadata.get("title", "Untitled")
    title_id = create_node(tx, "Title", {"name": title_name}, key="name")
    create_relation(tx, capability_id, title_id, "Capability", "Title", "HAS_TITLE")

    # === Context (global container)
    context_id = create_node(tx, "Context", {"industry": industry_name, "capability": capability_name}, key="industry")
    create_relation(tx, title_id, context_id, "Title", "Context", "HAS_CONTEXT")

    # === Insights (summary + highlights)
    insights = data.get("insights", {})
    if insights:
        insight_id = create_node(tx, "Insight", {"summary": insights.get("summary", "")}, key="summary")
        create_relation(tx, context_id, insight_id, "Context", "Insight", "HAS_INSIGHT")

        for hl in insights.get("highlights", []):
            hl_id = create_node(tx, "Highlight", {"text": hl}, key="text")
            create_relation(tx, insight_id, hl_id, "Insight", "Highlight", "HAS_HIGHLIGHT")

    # === Challenges
    for ch in data.get("challenges", []):
        ch_type = ch.get("type")
        if ch_type:
            ch_id = create_node(tx, "Challenge", {
                "type": ch_type,
                "description": ch.get("description", "")
            }, key="type")
            create_relation(tx, context_id, ch_id, "Context", "Challenge", "HAS_CHALLENGE")

    # === Actions
    for action in data.get("actions", []):
        action_type = action.get("type")
        if action_type:
            act_id = create_node(tx, "Action", {
                "type": action_type,
                "description": action.get("description", "")
            }, key="type")
            create_relation(tx, context_id, act_id, "Context", "Action", "HAS_ACTION")

    # === Technologies
    for tech in data.get("technologies", []):
        tech_name = tech.get("name")
        if tech_name:
            tech_id = create_node(tx, "Technology", {
                "name": tech_name,
                "solution": tech.get("solution", "")
            }, key="name")
            create_relation(tx, context_id, tech_id, "Context", "Technology", "HAS_TECHNOLOGY")






# def insert_all_from_folder(folder_path):
#     files = [f for f in os.listdir(folder_path) if f.endswith(".json")]
#     with driver.session() as session:
#         for file_name in files:
#             file_path = os.path.join(folder_path, file_name)
#             try:
#                 with open(file_path, "r", encoding="utf-8") as f:
#                     data = json.load(f)
#                 session.write_transaction(insert_from_json, data)
#                 print(f"✅ Importé : {file_name}")
#             except Exception as e:
#                 print(f"❌ Erreur avec {file_name} : {e}")

# # === Lancement
# insert_all_from_folder("json_Chemicals_risks")
import os
import json

def insert_all_from_nested_folders(root_folder):
    with driver.session() as session:
        for subdir, _, files in os.walk(root_folder):
            for file_name in files:
                if file_name.endswith(".json"):
                    file_path = os.path.join(subdir, file_name)
                    try:
                        with open(file_path, "r", encoding="utf-8") as f:
                            data = json.load(f)
                        session.write_transaction(insert_from_json, data)
                        print(f"✅ Importé : {file_path}")
                    except Exception as e:
                        print(f"❌ Erreur avec {file_path} : {e}")

# === Lancement
insert_all_from_nested_folders("json_theme_operation")

print("✅ Tous les fichiers ont été importés.")
driver.close()
