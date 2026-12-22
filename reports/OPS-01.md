# Antigravity 委任手順 01

PROMPT 02以降のASTRA向け。調査開始は依頼を受けてから。AGENTS.md と MASTER_PROTOCOL.md を優先。既存の agy ログインと Gemini 利用枠を使用し、有料API、グローバル設定変更、権限の一括許可は使わない。

## 開始前

1. git status と最新計画を確認。委任元はコミット済みHEAD。未コミット資料は自動送信しない。agy usage で残枠を確認。利用枠が少なければ新規起動を控える。
2. 初回や環境変更時だけ `python3 tools/agy01.py smoke`。計算と公開ページ見出しの回答検査。成功は疎通の目安で、実際の検索履歴や別サイトへのアクセスを保証しない。同一HEADの成功分はキャッシュされる。
3. ASTRAが対象・ID範囲・出典要件・反証・完了条件を小分けにし、Git対象外の local/ にJSONを作る。各タスクは独立で、前タスクの結果は自動共有しない。公開可能な最小限の資料を prompt に含める。秘密・個人情報は不可。規約2本はHEADから自動添付。調査時は日付・根拠箇所・区分・独立性・確度とURLを明示させる。

```json
{"id":"demo-01","tasks":[
  {"id":"work-01","role":"work","prompt":"動作確認。外部検索せず、100円×3点の合計を答える。"}
]}
```

## 実行

```sh
python3 tools/agy01.py local/demo-01.json
python3 tools/agy01.py local/demo-01.json --status
```

- work は Gemini Carbon Medium、audit は Gemini Neon Medium。各タスクを別プロセス・別ブランチ・別worktreeで実行。同じジョブは順次処理。独立領域は異なるジョブIDで並行実行できる。重複起動はロックで防止。進捗はID、モデル、状態、秒数だけ。CLI出力全体をASTRAの会話に貼らない。
- 保存先は `$(git rev-parse --git-common-dir)/agy01/<ジョブID>/`。各IDの .json が状態、.md が未承認回答。smokeにはHEAD短縮値が付く。正常な作業場所は片付け、予期しない編集は残して停止する。保存は1件完了ごと。途中の回答は採用しない。
- 標準上限は1件30分。起動側でも長時間待てるようにし、必要なら `--timeout 2700`（秒）。同じコマンドの再実行でreview済みの内容ハッシュを検査し、未完了分だけ再試行。失敗の自動再送はしない。プロセス強制終了後のrunningはロック解放後に再開できる。入力やHEADが変わったら未完了分だけ新IDへ移す。
- permission は規約と必要な公開資料を直接添付し、シェル操作を求めない形式へ変更。timeout は細分化。blocked は取得先、incomplete は出力形式、cli-error は認証・残枠・モデル名を確認。inspect-worktree は差分確認まで保全。無断で権限を拡大しない。分離はGit上の作業分離でありOSのアクセス制限ではない。
- 調査・整理・計算コード案を実務担当へ渡し、ASTRAは原典照合・重複排除・実行検証・採否判断に集中。障害時はまずAntigravityで原因を直して再開。Codexでの大量代替を自動起動しない。独立監査は成果物を点検後、必要箇所を別ジョブのauditに添付。自動的な合格判定やコミット、pushは行わない。採用した成果物と進捗は管理規約に沿い担当ブランチに記録する。
- 回帰試験は `python3 tools/test_agy01.py`。使い捨てのリポジトリと模擬CLIで実行し利用枠は消費しない。
