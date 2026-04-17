"""
ONA分析スクリプト
Slackエクスポート形式のダミーデータ → NetworkXで分析 → graph.json生成
"""
import json
from collections import defaultdict
import networkx as nx
from community import community_louvain


def load_slack_data(path="data/slack_export.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build_member_map(data):
    """id -> {name, team} のマッピング"""
    return {m["id"]: m for m in data["members"]}


def build_edges(data):
    """リプライベースでエッジを構築"""
    edge_counts = defaultdict(int)

    # スレッドごとに参加者をグループ化
    threads = defaultdict(set)
    for msg in data["messages"]:
        if "thread_ts" in msg:
            thread_key = (msg["channel"], msg["thread_ts"])
            threads[thread_key].add(msg["user"])
            # reply_toがある場合、直接のやり取りを記録
            if "reply_to" in msg:
                pair = tuple(sorted([msg["user"], msg["reply_to"]]))
                if pair[0] != pair[1]:
                    edge_counts[pair] += 1

    # 同一スレッド内の参加者同士もエッジ（重み低め）
    for thread_key, participants in threads.items():
        participants = list(participants)
        for i in range(len(participants)):
            for j in range(i + 1, len(participants)):
                pair = tuple(sorted([participants[i], participants[j]]))
                if pair[0] != pair[1]:
                    # リプライで既にカウント済みのペアは追加しない
                    if pair not in edge_counts:
                        edge_counts[pair] += 1

    return edge_counts


def analyze(data, edge_counts):
    """NetworkXでグラフ分析"""
    member_map = build_member_map(data)
    G = nx.Graph()

    # ノード追加
    for member in data["members"]:
        G.add_node(member["id"], name=member["name"], team=member["team"])

    # エッジ追加
    for (u, v), weight in edge_counts.items():
        G.add_edge(u, v, weight=weight)

    # 孤立ノードを除外して分析（後で戻す）
    connected = [n for n in G.nodes() if G.degree(n) > 0]
    G_connected = G.subgraph(connected).copy()

    # 中心性の計算
    degree_cent = nx.degree_centrality(G)
    betweenness_cent = nx.betweenness_centrality(G, weight="weight")

    # コミュニティ検出（Louvain法）
    if len(G_connected) > 0:
        partition = community_louvain.best_partition(G_connected, weight="weight")
    else:
        partition = {}

    # 孤立ノードにはコミュニティ番号を割り当て
    max_community = max(partition.values()) + 1 if partition else 0
    for node in G.nodes():
        if node not in partition:
            partition[node] = max_community

    return G, degree_cent, betweenness_cent, partition


def export_graph_json(data, G, degree_cent, betweenness_cent, partition, output="docs/graph.json"):
    """index.htmlと互換のgraph.jsonを出力"""
    member_map = build_member_map(data)

    nodes = []
    for node in G.nodes():
        m = member_map[node]
        nodes.append({
            "id": m["name"],
            "team": m["team"],
            "degree": round(degree_cent.get(node, 0), 3),
            "betweenness": round(betweenness_cent.get(node, 0), 3),
            "community": partition.get(node, 0)
        })

    links = []
    for u, v, d in G.edges(data=True):
        links.append({
            "source": member_map[u]["name"],
            "target": member_map[v]["name"],
            "weight": d["weight"]
        })

    result = {"nodes": nodes, "links": links}
    with open(output, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    return result


def print_summary(data, degree_cent, betweenness_cent, partition):
    """分析結果のサマリーを表示"""
    member_map = build_member_map(data)

    print("\n=== ONA分析結果 ===\n")

    print("【媒介中心性 TOP5（ブローカー）】")
    sorted_betweenness = sorted(betweenness_cent.items(), key=lambda x: x[1], reverse=True)
    for uid, score in sorted_betweenness[:5]:
        m = member_map[uid]
        print(f"  {m['name']} ({m['team']}): {score:.3f}")

    print("\n【次数中心性 TOP5（ハブ）】")
    sorted_degree = sorted(degree_cent.items(), key=lambda x: x[1], reverse=True)
    for uid, score in sorted_degree[:5]:
        m = member_map[uid]
        print(f"  {m['name']} ({m['team']}): {score:.3f}")

    print("\n【コミュニティ】")
    communities = {}
    for uid, comm in partition.items():
        if comm not in communities:
            communities[comm] = []
        communities[comm].append(member_map[uid]["name"])
    for comm_id, members in sorted(communities.items()):
        print(f"  コミュニティ {comm_id}: {', '.join(members)}")

    print("\n【孤立者（次数中心性 = 0）】")
    isolated = [uid for uid, score in degree_cent.items() if score == 0]
    if isolated:
        for uid in isolated:
            m = member_map[uid]
            print(f"  {m['name']} ({m['team']})")
    else:
        print("  なし")


def main():
    data = load_slack_data()
    edge_counts = build_edges(data)
    G, degree_cent, betweenness_cent, partition = analyze(data, edge_counts)
    export_graph_json(data, G, degree_cent, betweenness_cent, partition)
    print_summary(data, degree_cent, betweenness_cent, partition)
    print(f"\ndocs/graph.json を生成しました")


if __name__ == "__main__":
    main()
