# 第3回 解答

## 演習

- 第1回（素のLLM）とエージェントの回答の違い：
  - 第1回は事前知識のみで答えていたが、エージェントは必要に応じて外部ツールを呼び出し、その返り値を踏まえて回答する。
- `--trace` で見えたツール呼び出し（ツール名と引数）：
  - `save_learning_log({'topic': 'PEFT', 'summary': 'PEFTはモデルの一部だけを学習する手法である。'})`
- 1つの質問での LLM 呼び出し回数（`requests`）：
  - 1回（入力 575 tokens / 出力 35 tokens）
- 追加したツールと、docstring に書いた説明：
  - `save_learning_log(topic: str, summary: str)`：「学習したトピックと要約をログファイルに保存する。ユーザーが「学習ログに記録して」「今日の学びを保存して」と求めたときに使う。」

## 宿題

- 取り組んだレベル：発展（(a) Google ADK、(b) Pi）
- やったこと：
  1. **実装**：`app/tools.py` に JSONL 形式で追記する `save_learning_log` を作成し、`app/agent.py` で `requires_approval=True` と承認確認ループ（`y/n`）を実装した。
  2. **発展 (a)**：`app/adk_agent.py` を作成し、既存の `app/tools.py` を流用して Google ADK 上で動かした。
  3. **発展 (b)**：Codespaces で Pi を動かして挙動を確認し、`system-prompt.ts` と自分の `INSTRUCTIONS` を比較した。
- 結果：
  - **承認待ちフロー**：`save_learning_log` の実行前に停止し、`y` を入力すると `learning_log.jsonl` に保存された。
  - **Google ADK**：`make_quiz({'lecture': 2})` が呼び出され、LoRA の確認問題が出題された。
  - **Pi**：確認なしで `read app/agent.py:1-2000` を実行し、ファイル構成が簡潔にまとめられた。
- 気づき・疑問：
  - **`tool_plain` を噛ませる理由**：LLM は Python 関数を直接見られないため、関数定義や docstring から JSON Schema を自動生成し、型チェックや承認制御を後付けするために必要。
  - **JSON と JSONL の違い**：ログのように1件ずつ追記する用途では、配列全体を書き直す JSON より、末尾に1行足すだけで済み破損にも強い JSONL が向いている。
  - **`output_type=[str, DeferredToolRequests]` の意味**：通常回答（`str`）か承認待ち要求（`DeferredToolRequests`）のどちらかを返す型指定。ツール側の `requires_approval=True` と組み合わせて特定のツール実行時だけ止める。
  - **PydanticAI と Google ADK の違い**：プレーンな Python 関数（`app/tools.py`）はそのまま使い回せる。PydanticAI は型と自前のループで明示的に制御し、Google ADK はセッション・イベントストリームを前提にツール側（`FunctionTool(..., require_confirmation=True)`）で承認を指定する。
  - **Pi のシステムプロンプトの工夫**：固定ルールは最小限で、XML タグ（`<tools>`, `<rules>`, `<model>`, `<cwd>`）でブロック分けされている。これにより LLM が情報の境界を誤解せず、モデル切り替え時などに `diffSystemPromptSections` で変更部分だけ差分更新できる。