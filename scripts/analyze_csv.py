"""
CSV → ONA分析 → graph.json生成

CSVに自分のチームのデータを書けば、そのまま可視化できる。

使い方:
  python scripts/analyze_csv.py                           # デフォルト（data/interactions.csv → docs/graph.json）
  python scripts/analyze_csv.py my_team.csv               # 自分のCSVを指定
  python scripts/analyze_csv.py my_team.csv -o my.json    # 出力先も指定

CSV形式:
  source,target,weight,team_source,team_target
  田中,鈴木,16,Product,Engineering
  田中,吉田,14,Product,Sales
  ...

  weight = やり取りの回数（Slackのメッセージ数、メールの往復数など）
"""
import csv
import json
import sys
import networkx as nx
from community import community_louvain


def load_csv(path):
    """CSVを読み込んでエッジリストとチーム情報を返す"""
    edges = []
    teams = {}
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            src = row["source"]
            tgt = row["target"]
            w = int(row["weight"])
            edges.append((src, tgt, w))
            if "team_source" in row:
                teams[src] = row["team_source"]
            if "team_target" in row:
                teams[tgt] = row["team_target"]
    return edges, teams


def analyze(edges, teams):
    """NetworkXで中心性とコミュニティを計算"""
    G = nx.Graph()
    for src, tgt, w in edges:
        G.add_edge(src, tgt, weight=w)

    degree = nx.degree_centrality(G)
    betweenness = nx.betweenness_centrality(G)

    # コミュニティ検出（Louvain法）
    community_map = community_louvain.best_partition(G, weight="weight")

    return G, degree, betweenness, community_map


def export_json(G, teams, degree, betweenness, community_map, output):
    """index.htmlと互換のgraph.jsonを出力"""
    nodes = [
        {
            "id": name,
            "team": teams.get(name, "Unknown"),
            "degree": round(degree.get(name, 0), 3),
            "betweenness": round(betweenness.get(name, 0), 3),
            "community": community_map.get(name, 0),
        }
        for name in G.nodes()
    ]
    links = [
        {"source": u, "target": v, "weight": d["weight"]}
        for u, v, d in G.edges(data=True)
    ]

    with open(output, "w", encoding="utf-8") as f:
        json.dump({"nodes": nodes, "links": links}, f, ensure_ascii=False, indent=2)


def print_summary(G, teams, degree, betweenness, community_map):
    """分析結果を表示"""
    print("\n=== ONA分析結果 ===\n")

    print("【媒介中心性 TOP5（ブローカー）】")
    for name, score in sorted(betweenness.items(), key=lambda x: x[1], reverse=True)[:5]:
        team = teams.get(name, "?")
        print(f"  {name} ({team}): {score:.3f}")

    print("\n【次数中心性 TOP5（ハブ）】")
    for name, score in sorted(degree.items(), key=lambda x: x[1], reverse=True)[:5]:
        team = teams.get(name, "?")
        print(f"  {name} ({team}): {score:.3f}")

    print("\n【コミュニティ】")
    comms = {}
    for name, cid in community_map.items():
        comms.setdefault(cid, []).append(name)
    for cid, members in sorted(comms.items()):
        print(f"  コミュニティ {cid}: {', '.join(members)}")

    isolated = [n for n in G.nodes() if G.degree(n) == 0]
    if isolated:
        print("\n【孤立者】")
        for name in isolated:
            print(f"  {name} ({teams.get(name, '?')})")


def main():
    csv_path = sys.argv[1] if len(sys.argv) > 1 else "data/interactions.csv"
    output = "docs/graph.json"
    if "-o" in sys.argv:
        idx = sys.argv.index("-o")
        output = sys.argv[idx + 1]

    edges, teams = load_csv(csv_path)
    G, degree, betweenness, community_map = analyze(edges, teams)
    export_json(G, teams, degree, betweenness, community_map, output)
    print_summary(G, teams, degree, betweenness, community_map)
    print(f"\n{output} を生成しました")


if __name__ == "__main__":
    main()
