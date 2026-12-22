# 競合比較 CSV 全列定義 (`competitor-comparison.csv`)

本ドキュメントは [competitor-comparison.csv](./competitor-comparison.csv) の全 27 列のスキーマ定義および競合防止ルールを定めます。

> [!IMPORTANT]
> 現在 `competitor-comparison.csv` は **ヘッダー行のみ** で初期化されています。ASTRA の承認・指示があるまで実データ行は追加しません。

---

## 1. ファイル仕様

- **文字コード**: UTF-8（BOM なし）
- **改行コード**: LF (`\n`)
- **区切り文字**: カンマ (`,`)
- **クォート規則**: RFC 4180 準拠（カンマ・改行・ダブルクォートを含むセルは `"` で囲み、内部の `"` は `""` にエスケープ）
- **複数値の区切り**: セミコロン (`;`)（例: `SRC-20261222-001;SRC-20261222-002`）
- **未確認値の扱い**: 推測で埋めず、区分列には `不明点`、値列には `不明` と明記する

---

## 2. 共通許容値（情報区分・レビュー状態）

- **情報区分 (`*_classification`) の許容値（5 区分固定）**:
  - `事実`
  - `企業による主張`
  - `推計`
  - `仮説`
  - `不明点`
- **レビュー状態 (`review_status`) の許容値**:
  - `draft`（起案・作業中）
  - `astra_review`（ASTRA 確認待ち）
  - `approved`（ASTRA による重複・出典・論理整合性確認済み）

---

## 3. 全列定義（全 27 列）

| # | 列名 | 日本語名 | 型 | 必須 | フォーマット / 許容値 | 定義・記述ルール |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `case_id` | 事例ID | string | 必須 | `CASE-NNN`（一意キー） | `cases/` 配下の対応事例ファイルと 1 対 1 で一致する固有 ID |
| 2 | `company_name` | 企業名 | string | 必須 | 正式法人名 / 運営主体名 | 競合サービスを提供する企業・組織名 |
| 3 | `product_name` | 製品・サービス名 | string | 必須 | 正式サービス名 | 比較対象となる製品・サービス名 |
| 4 | `category` | カテゴリ・市場領域 | string | 必須 | 自由記述（用語統一） | 市場カテゴリまたはポジショニング領域 |
| 5 | `target_segment` | 主要ターゲット層 | string | 必須 | 自由記述 / `不明` | 主な対象顧客層・業種・規模 |
| 6 | `region` | 対象地域 | string | 必須 | 例: `JP`, `US`, `Global` / `不明` | 主な展開エリア・提供地域 |
| 7 | `business_model` | ビジネスモデル | string | 必須 | 例: `SaaS`, `従量課金`, `受託`, `不明` | 収益構造・提供形態の要約 |
| 8 | `pricing_summary` | 価格・料金体系要約 | string | 必須 | 自由記述 / `不明` | 公開価格・プラン構成・課金単位の簡潔な要約 |
| 9 | `pricing_classification` | 価格情報の区分 | enum | 必須 | `事実` / `企業による主張` / `推計` / `仮説` / `不明点` | `pricing_summary` の情報区分 |
| 10 | `core_features` | 主要機能・提供価値 | string | 必須 | `;` 区切り要約 / `不明` | 確認できた主要機能・提供価値 |
| 11 | `differentiation` | 差別化ポイント | string | 必須 | 自由記述 / `不明` | 競合が訴求または実現している差別化要素 |
| 12 | `differentiation_classification` | 差別化情報の区分 | enum | 必須 | `事実` / `企業による主張` / `推計` / `仮説` / `不明点` | `differentiation` の情報区分 |
| 13 | `distribution_channel` | 流通・獲得チャネル | string | 必須 | `;` 区切り要約 / `不明` | 主な販売・顧客獲得経路（直販、代理店、PLG 等） |
| 14 | `scale_or_traction` | 規模・実績指標 | string | 必須 | 数値・時期含む要約 / `不明` | 導入社数、ユーザー数、売上、資金調達等の公開指標 |
| 15 | `scale_classification` | 規模・実績の区分 | enum | 必須 | `事実` / `企業による主張` / `推計` / `仮説` / `不明点` | `scale_or_traction` の情報区分 |
| 16 | `strengths` | 強み | string | 任意 | `;` 区切り要約 | 根拠に基づく強み（区分と詳細は `cases/` に記載） |
| 17 | `weaknesses_or_gaps` | 弱み・課題 | string | 任意 | `;` 区切り要約 | 根拠に基づく弱み・未対応領域 |
| 18 | `unknowns` | 不明点・未確認事項 | string | 必須 | `;` 区切り要約 / `なし` | 公開情報から確認できなかった重要項目 |
| 19 | `source_ids` | 出典ID一覧 | string | 必須 | `SRC-YYYYMMDD-NNN` の `;` 区切り | 本行の全記述を支える `sources/` 上の出典 ID 群 |
| 20 | `primary_source_url` | 主要出典URL | string | 必須 | `https://...` | 最も根拠性の高い一次情報・公式ページの URL |
| 21 | `published_date` | 主要出典の公開日 | string | 必須 | `YYYY-MM-DD` または `不明` | `primary_source_url` の公開日（推測禁止） |
| 22 | `verified_date` | 確認日 | string | 必須 | `YYYY-MM-DD` | 担当エージェントが内容を確認した日付 |
| 23 | `evidence_summary` | 根拠要約 | string | 必須 | 自由記述 | 価格・実績・差別化等を裏付ける該当箇所や算出前提の要約 |
| 24 | `related_hypothesis_ids` | 関連仮説ID一覧 | string | 任意 | `HYP-NNN` の `;` 区切り / `なし` | 本事例が支持または反証に関わる仮説 ID 群 |
| 25 | `owner_agent` | 担当エージェント | string | 必須 | 例: `Neon` | 本事例行の作成・確認を担当したエージェント名 |
| 26 | `review_status` | レビュー状態 | enum | 必須 | `draft` / `astra_review` / `approved` | ASTRA による検証ステータス |
| 27 | `last_updated` | 最終更新日 | string | 必須 | `YYYY-MM-DD` | 本行の最終更新日 |

---

## 4. 共有 CSV 競合防止・更新ルール

1. **同時直接編集の禁止**: 複数エージェントが並列ブランチ上で `data/competitor-comparison.csv` を直接同時編集してはならない。
2. **事例ファイル先行**: 各エージェントは自身の worktree / ブランチで `sources/` と `cases/` を作成し、ASTRA レビューに提出する。
3. **単一統合窓口**: `data/competitor-comparison.csv` への行追記・更新は、ASTRA（または ASTRA が指定する単一の統合担当）が、重複・出典・論理整合性を確認した後に実施して `main` へ統合する。
4. **秘密情報混入の禁止**: CSV のいかなる列にも API キー、認証情報、個人情報（個人名・メールアドレス・電話番号等）を含めない。
