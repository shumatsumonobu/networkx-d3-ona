# NetworkX × D3.js — 組織ネットワーク分析（ONA）

![Python](https://img.shields.io/badge/Python-NetworkX-3776AB?logo=python&logoColor=white)
![D3.js](https://img.shields.io/badge/D3.js-v7-F9A03C?logo=d3.js&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

**「あの人が辞めたら終わる」——感覚ではなくグラフで構造を掴み、打ち手を考える**

ONA（Organizational Network Analysis）は、「誰と誰がやり取りしているか」をデータにして、組織の見えない構造を炙り出す手法

海外ではプラットフォーム＋コンサルで数千万円規模になるが、高いのは技術ではなくコンサルの人件費。計算と可視化の部分は NetworkX と D3.js で再現できる

## デモ

https://shumatsumonobu.github.io/networkx-d3-ona/

![ネットワーク全体図](screenshots/network-overview.png)

4チーム（Product / Engineering / Sales / Design）21人のサンプルデータを4つのビューで分析できる

| ビュー | 何がわかるか | ベースとなるフレームワーク |
|--------|------------|------------------------|
| **ネットワーク** | 全体構造。ホバーで接続先をハイライト、クリックで固定 | — |
| **3%ルール** | 組織の3%のインフルエンサーが85%の社員にリーチできる | Innovisor |
| **理想の接続** | 今のネットワークに足りない接続を点線で表示 | Rob Cross |
| **出社スケジュール** | やり取りが多いチームを同じ出社日に配置 | MIT Sloan |

**ホバーで詳細表示** — ツールチップに中心性の数字が出る

![田中さんにホバー](screenshots/network-hover.png)

**3%ルール** — 組織の3%のインフルエンサーからのリーチを可視化

![3%ルール](screenshots/three-percent-rule.png)

**理想の接続** — 今のネットワークに足りない接続を点線で表示

![理想の接続](screenshots/ideal-connections.png)

**出社スケジュール** — やり取りが多いチームを同じ出社日に配置

![出社スケジュール](screenshots/office-schedule.png)

## 分析手法

### 中心性指標（NetworkX）

| 指標 | NetworkX 関数 | 何を見てるか |
|------|--------------|-------------|
| 次数中心性 | `nx.degree_centrality()` | やり取り相手が何人いるか。多い人が **ハブ** |
| 媒介中心性 | `nx.betweenness_centrality()` | この人を経由しないと届かない情報がどれだけあるか。高い人が **ブローカー** |
| コミュニティ | `community_louvain.best_partition()` | やり取りの密度でグループを自動検出（Louvain法） |

ハブは「忙しい人」、ブローカーは「いなくなるとヤバい人」。似ているようで違う

### サンプルデータの分析結果

| 名前 | チーム | 次数中心性 | 媒介中心性 | コミュニティ |
|------|--------|-----------|-----------|-------------|
| **田中** | **Product** | **0.65** | **0.19** | **1** |
| 鈴木 | Engineering | 0.55 | 0.16 | 0 |
| 吉田 | Sales | 0.50 | 0.18 | 2 |
| 中村 | Design | 0.25 | 0.04 | 3 |
| 森 | Sales | 0.45 | 0.06 | 2 |

田中（Product）が4チーム間の橋渡しをほぼ一手に担っている。この人が抜けるとチーム間の情報が断絶する

## 海外ONA事例

### 欧州大手銀行（Humanyze）

同じ顧客セグメント・構造の2支店でパフォーマンスに300%以上の差が出ていた。ONAで調べたら、低パフォーマンス支店ではオフィスレイアウトがコミュニケーションを物理的に阻害していた。サブグループが孤立し、情報が届かない人がいた

- 打ち手: フリーアドレス導入、グループボーナス制度、チームビルディング予算確保
- 結果: 売上11%増（翌年10億ドル規模に到達）
- https://humanyze.com/case-studies-european-bank/

### グローバル消費財メーカー（M&A統合）

合併後、部門によってパフォーマンスが不均一。ONAで見たら、収益成長が遅い部門は旧組織間のつながりが極端に少なかった。旧A社・旧B社の社員がレガシー同士で固まっている

- 打ち手: 統合が進んでいない部門にターゲットを絞った介入
- 示唆: ONA無しだと「組織図上は統合完了」で見落とされていたサイロ
- https://www.linkedin.com/pulse/network-analysis-enhances-merger-integration-rob-cross

### パターン別の事例

| パターン | 出典 | 発見 | アクション | 結果 |
|---------|------|------|-----------|------|
| **ブローカー依存** | 石油会社事例 | Mitchellが生産部門と他部門を繋ぐ唯一の接点 | 冗長な接続を構築、後継者計画 | 単一障害点を解消 |
| **チーム間サイロ** | TechInnovate（5万人・20カ国） | 部門横断コラボが社員の15%だけ | 3ヶ月ローテーション、ランダムペアリング | コラボ60%増、リリース35%短縮、従業員満足度25%向上、特許出願20%増 |
| **イノベーション源の誤認** | Fortune 500企業 | イノベーションの中心がIT部門ではなくマーケティングの小チーム | そのチームへリソース再配分 | 製品ローンチ30%増（1年間） |
| **孤立ノード→離職** | Rob Cross | 勤続年数が長いのにネットワーク接続が少ない社員の上位5名を特定 | メンター配置、統合速度モニタリング | 6ヶ月以内に80%が退職（未介入の場合） |
| **協働過負荷** | Teamspective | 全社員の15〜20%がつながりすぎ | 44人超の接続を持つ社員を特定 | 無駄な協働工数の18〜24%を回収 |

> 孤立＝問題とは限らない。1人で集中して成果を出している人もいる。グラフは構造を見せるだけで、評価には使わない

## フレームワーク

| フレームワーク | 提唱 | コンセプト | 実績 |
|--------------|------|-----------|------|
| **3%ルール** | Innovisor | 組織の3%のインフルエンサーを特定 → 85%にリーチ | 40拠点・15ヶ国の物流企業で4週間で成果 |
| **現状→理想モデル** | Rob Cross | 現状 vs 理想ネットワークのギャップに集中投資 | 高インパクト介入ポイントの特定 |
| **クラスター出社最適化** | MIT Sloan | ONAでクラスター分け → 出社日を設計 | 対面コラボ77%カバー、社員希望82%充足 |

## グラフを見たら何をするか

可視化して終わりではない。パターンを読んで、打ち手を考えるところまでがONA

| グラフで見えたパターン | まずやること | 具体的な打ち手 |
|---------------------|------------|--------------|
| **1人にエッジが集中** | その人が抜けた場合の影響範囲を確認 | 接続先の中からサブブリッジ候補を選び、意図的にチーム間のやり取りに巻き込む |
| **チーム間の線が細い/ない** | どのチーム間が断絶しているか特定 | キーコネクターを3ヶ月ローテーション、バーチャルコーヒールーレットでランダムペアリング |
| **端に孤立ノードがいる** | まず本人に話を聞く（孤立＝問題とは限らない） | メンター配置、インフォーマルリーダーとのペアリング、プロジェクトへの巻き込み |
| **特定の人の接続が多すぎる** | 接続数が44人超なら燃え尽きリスク | 協働の棚卸し。不要な会議・チャネルから外す。無駄な協働工数の18〜24%は回収できる |
| **組織図とコミュニティがずれてる** | 実態のグループ分けを確認 | 組織図を実態に合わせるか、意図的にクロスさせるか判断。どちらも正解になりうる |

> グラフは「見える化」で終わらない。「ここの線が細い」「この人に集中しすぎてる」が見えたら、それをチームの会話のきっかけにする

### 参考: 健全な組織の基準値（Teamspective）

| 指標 | 健全な範囲 |
|------|-----------|
| リーダーシップ距離 | 85〜90%が経営層から2ステップ以内 |
| サイロ指数 | 外部接続が限定的なチームが4〜8% |
| ボトルネックリスク | クリティカルコネクター8〜15人 |
| バーンアウトリスク | 高需要接続が44人超で危険 |

## なぜ数千万円になるのか

ツール自体は$5〜48/ユーザー程度で、1000人規模でもツール代だけなら年間数百万円。残りは全部コンサルの人件費:

- **サーベイ設計**: 「誰に何を聞くか」を組織の課題ごとにカスタマイズ
- **プライバシー・法務対応**: GDPR/CCPA準拠、メタデータと内容の線引き、従業員の信頼確保
- **結果の解釈**: グラフから「だからどうする」を読み解くには組織文脈の理解が必要。数値だけでは判断できない
- **打ち手の実行支援**: インフルエンサーとのワークショップ、1on1、チーム再編の提案

従来型だと3〜6ヶ月かけて外部コンサルタントがプロセス全体に張りつく（Teamspective）

### ONAツール・プラットフォーム

| ツール | 特徴 | データソース | 価格帯 |
|--------|------|-------------|--------|
| Microsoft Viva Insights | M365ネイティブ統合 | Microsoft 365 | $48/ユーザー/年 |
| Worklytics | 25+コネクタ、400+メトリクス | Slack, Google, M365等 | デモ依頼制 |
| Humanyze | MIT Media Lab発、対面計測にも対応 | メール+物理センサー | デモ依頼制 |
| Polinode | ネットワーク可視化特化 | サーベイ+パッシブデータ | $3/回答者 |
| TrustSphere | メールログからリレーションシップグラフ | メール・コラボツール | デモ依頼制 |

いずれもコンサル込みの総額は非公開で、デモ依頼→個別見積もりの流れになる

## 批判・プライバシー懸念

ONAには構造的な限界と倫理的なリスクがある。導入前に知っておくべき点:

- **匿名化の困難さ**: ネットワークサーベイでは回答者の匿名化がほぼ不可能。名前を保存しないとマッチングできない
- **同意の非対称性**: 「あなたは誰とやり取りしてますか」と聞かれた側は回答を拒否できるが、名前を挙げられた側は同意を拒否できない
- **職場監視との境界**: メール・チャットのメタデータ収集は「職場監視」と受け取られるリスクがある。データ収集の目的と範囲をチームに事前説明することが必須
- **既存権力構造への脅威**: ONAが非公式のインフルエンサーを可視化すると、既存のヒエラルキーが脅かされ、管理層から反発が出ることがある
- **質の不可視性**: メタデータはインタラクションの量しか捉えられない。メールの数≠信頼関係。量が多い＝関係が良い、ではない

## 自分のチームで試す

### 前提

- Python 3.9+
- Node.js 18+

```bash
git clone https://github.com/shumatsumonobu/networkx-d3-ona.git
cd networkx-d3-ona
pip install -r requirements.txt
npm install
```

### 方法1: CSVから分析

`data/interactions.csv` を自分のチームに書き換える

```csv
source,target,weight,team_source,team_target
Alice,Bob,12,Frontend,Backend
Alice,Charlie,8,Frontend,Design
Bob,Charlie,3,Backend,Design
```

`weight` は概算で十分。週に何回くらいやり取りしてるか、で構造は見える

```bash
python scripts/analyze_csv.py                        # デフォルト（data/interactions.csv → docs/graph.json）
python scripts/analyze_csv.py my_team.csv            # 自分のCSVを指定
python scripts/analyze_csv.py my_team.csv -o my.json # 出力先も指定
```

### 方法2: Slackエクスポートから分析

[Slackのワークスペースデータをエクスポート](https://slack.com/help/articles/201658943)して、JSONをそのまま使える

```bash
python scripts/analyze.py  # data/slack_export.json → docs/graph.json
```

### 可視化

CSVを書き換えて `analyze_csv.py`（または `analyze.py`）を実行したら、`docs/graph.json` が更新される。あとはブラウザで確認するだけ:

```bash
npm run dev  # localhost:3000 で可視化
```

## ファイル構成

```
├── README.md
├── requirements.txt        # Python依存（networkx, python-louvain）
├── package.json            # npm run dev でローカルサーバー起動
├── docs/                   # GitHub Pages 配信ディレクトリ
│   ├── index.html          # D3.js インタラクティブ可視化
│   └── graph.json          # NetworkX 分析結果（自動生成）
├── scripts/                # 分析スクリプト
│   ├── analyze.py          # Slack JSON → graph.json
│   └── analyze_csv.py      # CSV → graph.json
└── data/                   # 入力データ
    ├── interactions.csv    # サンプルCSV（4チーム21人）
    └── slack_export.json   # サンプルSlackデータ
```

## 参考文献

- [Humanyze — European Bank Case Study](https://humanyze.com/case-studies-european-bank/)
- [Rob Cross — Network Analysis Enhances Merger Integration](https://www.linkedin.com/pulse/network-analysis-enhances-merger-integration-rob-cross)
- [Rob Cross — What is Organizational Network Analysis?](https://www.robcross.org/what-is-organizational-network-analysis/)
- [Lead.app — ONA Real World Examples](https://www.lead.app/organizational-network-analysis-real-world-examples/)
- [Teamspective — Organizational Network Analysis](https://teamspective.com/blog/organizational-network-analysis/)
- [Worklytics — Best ONA Tools 2025](https://www.worklytics.co/resources/best-organizational-network-analysis-tools-2025-worklytics-vs-competitors)
- [Innovisor — The Three Percent Rule](https://www.innovisor.com/2017/05/30/how-to-rethink-change-with-the-three-percent-rule/)
- [Innovisor — LogisticCo Case Study](https://www.innovisor.com/2020/12/07/case-study-successful-change-with-organizational-network-analysis/)
- [MIT Sloan — Optimizing Return-to-Office with ONA](https://sloanreview.mit.edu/article/optimizing-return-to-office-strategies-with-organizational-network-analysis/)
- [Deloitte — Harnessing Organization Network Analysis](https://www.deloitte.com/us/en/services/consulting/blogs/human-capital/harnessing-organization-network-analysis.html)
- [Harvard D^3 — Overcoming Common ONA Pitfalls](https://d3.harvard.edu/platform-peopleanalytics/submission/organizational-network-analysis-overcoming-common-pitfalls/)
- [Visible Network Labs — Ethics of Social Network Analysis](https://visiblenetworklabs.com/2021/05/24/the-ethics-of-social-network-analysis/)
- [McKinsey — Five Bold Moves to Transform Culture](https://www.mckinsey.com/capabilities/people-and-organizational-performance/our-insights/five-bold-moves-to-quickly-transform-your-organizations-culture)

## ライセンス

MIT
