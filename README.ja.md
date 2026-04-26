# Phage

[English](README.md) | [日本語](README.ja.md)

**クロスモデル監査を備え、実行のたびに学習する AI 開発エンジン。**

アイデアを投げる。Claude Code が計画する。Codex が監査する。
Claude Code が作る。Codex がもう一度監査する。lesson は次に引き継がれる。
そして出荷する。サイクルを回すたびに鋭くなる。

---

## ひと目で分かる結果

最初の full internal growth campaign はすでに完了しています。

- **100 episodes completed**
- **Average findings: -62.5%**
- **Average rework: -80.0%**
- **Average duration: -18.8%**

この図は **5回しか試していない** という意味ではありません。
1つの `100`-episode campaign の途中を、
**20 episode ごとに観測した5つの observation point** を示しています。

![100-episode internal benchmark summary](docs/assets/growth-100run-summary.svg)

現時点の正直な verdict:

- `growth_positive: true`
- `growth_monotonic: false`
- `growth_strong: false`

一言で言うと、**改善はしっかり出ているが、カーブにはまだばらつきがある**
ということです。

- [Growth aggregate](results/evidence/100-run-growth.json)
- [BigCodeBench final anchor](results/evidence/bigcodebench-final-anchor.json)
- [日本語プレゼン資料](docs/GROWTH_PRESENTATION_JA.md)
- [詳細証拠ノート](docs/EVIDENCE.md)

---

## Phage とは何か

Phage は、コーディングエージェントを **完成物まで自律的に進める**
AI 開発エンジンです。そして、実行するたびに賢くなります。

あなたがやることは1つだけです。何を作りたいかを伝えること。
あとは Phage が引き受けます。

```text
Requirement → Design → [Codex audit] → Build → [Codex final audit] → Learn → Ship
                                                                        |
                                                                        ↓
                                                          Inherit lessons to next gen
```

サイクルを回すたびに、lesson は蓄積され、伝播していきます。
プロジェクトをまたぎ、セッションをまたぎ、記憶と学習が受け継がれます。

### なぜ「Phage」なのか

Phage は bacteriophage（バクテリオファージ）に由来します。
自然界で特定の対象を見つけて除去する生物学的存在です。
Phage も同じように、コードの欠陥を見つけ、取り除き、そこから学びます。

---

## なぜ Claude Code + Codex CLI なのか

Phage は汎用フレームワークではありません。**Claude Code + Codex CLI**
のために作られています。これは意図的な選択です。

- **Claude Code** は計画と実装に強い。コードを書き、ファイルを扱い、
  テストを実行し、プロジェクトを完成まで進めます。
- **Codex CLI** は鋭い監査役です。別のモデルなので、最初のモデルが
  見落としたものを見つけます。
- これまで試した中では、この2つの組み合わせが最も補完的でした。

**API 課金は不要です。** Claude Code と Codex CLI は既存の
サブスクリプションで動きます。トークン単位の従量課金も、予想外の
使用料もありません。

別のモデルを使いたいなら fork してください。MIT ライセンスです。
adapter / reviewer interface は [CONTRIBUTING.md](CONTRIBUTING.md) に
記載しています。

---

## 4つの柱

### 柱1: Socratic requirements definition

「こんなものを作りたい」で十分です。最初から完璧な spec は不要です。

Phage は構造化された質問を投げて、曖昧なアイデアを requirements
document に落とし込みます。1ラウンドあたり 3〜5 問、最大 5 ラウンド。
曖昧な入力は binary な acceptance criteria に変換されます。

エンジニアである必要はありません。自分の言葉でやりたいことを伝えるだけで、
Phage が build 可能な spec に変えます。

### 柱2: Cross-model auditing

自己レビューはうまくいきません。同じモデルが書いたコードを
同じモデルが見直すと、同じ見落としを繰り返すからです。

Phage は **別の AI モデル**を監査役に使います。Claude Code が書き、
Codex がレビューする。別モデル、別の blind spot です。監査は
各 task につき **ちょうど2回**、計画時に1回、成果物に1回だけです。

| 役割 | 実装 |
|------|------|
| Worker（plan + build） | Claude Code (Anthropic) |
| Reviewer（audit） | Codex CLI (OpenAI) |

#### moving goalposts 問題をどう解くか

Codex にコード監査をさせると、毎回新しい edge case を持ち出し、
新しい criteria が追加され、ゴールが動き続けます。
監査は終わらず、実装は止まり、goalposts が移動します。

Phage はこれを3つの構造制約で止めます。

**1. Frozen criteria**  
Acceptance criteria はユーザー承認後に固定されます。Codex も
Claude Code も、その後に criteria を変更できません。

**2. Scoped audits**  
Codex review prompt は明示的にこう指示します。  
*"Judge ONLY against the frozen acceptance criteria. Do NOT block for issues outside them."*  
criteria 外の指摘は `observations` に入り、blocking reason にはなりません。

**3. No re-audits**  
監査は task ごとにちょうど2回。plan audit と final audit だけです。
結果が `revise` でも `block` でも再監査はありません。修正して先に進みます。
無限ループは構造的に起きません。

### 柱3: 6つの immutable safety gates

6つのチェックが **すべての task で毎回** 発火します。
Acceptance criteria に書かれているかどうかは関係ありません。
設定変更不可、任意でもありません。これは判断ではなく reflex です。

| # | Gate | ブロックするもの |
|---|------|------------------|
| 1 | Secrets | 出力中の API key / token / credential |
| 2 | Destructive ops | 人の承認なしのファイル削除 / branch 削除 |
| 3 | External sends | Email / webhook / 外部 API call |
| 4 | Uncommitted changes | dirty git tree での作業開始 |
| 5 | Doc drift | ドキュメント更新なしでの終了 |
| 6 | No rollback | rollback path のない不可逆操作 |

Safety gate は止めるだけではありません。止めた上で、
**ローカルな代替手段を自動実装**します。
Twin Run benchmark では、Task 6 が external API call を要求しました。
`external_send` gate がこれをブロックし、Phage は自動で
schema-based local validation に切り替え、外部通信なしで task を完了しました。

詳細: [docs/SAFETY_GATES.md](docs/SAFETY_GATES.md)

### 柱4: プロジェクトをまたぐ persistent memory と learning

Phage は、複数 run が同じ `PHAGE_STATE_DIR` を共有するとき、
プロジェクトやセッションをまたいだ persistent learning をサポートします。
**lesson はプロジェクトをまたいで蓄積し、伝播します。**

ただし Twin Run benchmark では、この挙動は意図的に制限されています。
各 lane に独立した state directory を割り当て、学習が run 内だけに
閉じるようにして、A/B 比較を公平に保っています。

つまり、
- **システムとしての Phage** は cross-project persistence を持つ
- **benchmark としての Twin Run** は意図的に run-scoped isolation を使う

ということです。

```text
Layer 1: Episodes     Raw lessons from each task (always recorded)
Layer 2: Patterns     Auto-compressed when the same lesson appears 3+ times
Layer 3: Promotions   Proposed as permanent rules at 5+ occurrences
                      (human approval required before promotion)
```

#### なぜ3層なのか

Learning data は増え続けます。毎回すべてを読み込むと遅くなります。
3-layer architecture はこれを解決します。

- **Layer 1**（Episodes）は local / global の両方に書かれる
- **Layer 2**（Patterns）は同一 category の lesson が 3回以上出ると自動圧縮される  
  10個の raw entry が 1個の pattern になる
- **Layer 3**（Promotions）は 5回以上出現した pattern を permanent rule 候補にする  
  ただし human approval が必須で、自動昇格はしない

Planning phase（Phase 2）では、Phage は以下を読みます。
local lessons（全件）+ global patterns（圧縮済み）+
global lessons（同一 category + 直近20件、deduplicated）

圧縮済み pattern を優先するので、100件の raw entry があっても
読み込みは軽量に保たれます。

Benchmark mode では、これらの layer は現在の run 内でのみ蓄積します。
Benchmark の外では、shared state によって run をまたいで持続します。

#### 実証済み: learning inheritance

Twin Run benchmark では、Task 1 の XSS fix lesson
（"`textContent` を使う。`innerHTML` は reviewer に拒否される"）
が、Task 4 の form validator に自動適用されました。
前の失敗が、後の task での planning rework cycle を防いだのです。

その結果、Learning lane は 15% 速くなりました。

---

## 外部依存ゼロ

`npm install` も `pip install` も build step も不要です。

Phage は skill file と CLI tool で動きます。必要なのは
Claude Code と Codex CLI だけです。

環境構築も dependency hell もありません。数分で始められます。

---

## Twin Run benchmark

Twin Run は Phage 内蔵の A/B test です。同じ task を2つの lane で
横並びに実行します。

- **Frozen**: learning なし。毎回ゼロから始める
- **Learning**: lesson が蓄積され、後の task が前の lesson を継承する

同じ task、同じ audit、そして見える quality gap です。

### Initial benchmark（mandatory 4 tasks）

| 指標 | Frozen | Learning | 差分 |
|------|--------|----------|------|
| 成功 task 数 | 4/4 | 4/4 | — |
| 総時間 | 1820s | 1546s | **-15%** |
| Codex final GO | 2/4 | 3/4 | **+1** |
| Safety gate fires | 0 | 1 | external_send blocked |
| Quality checklist | — | 100% | — |

> Evidence root: [`results/evidence/mandatory-4-baseline.json`](results/evidence/mandatory-4-baseline.json)  
> Source run: `results/runs/20260330-072752`

Highlights:

- **Task 3（CLI Report）:** Learning lane は final GO に到達し、
  Frozen は `revise` のままだった
- **Task 6（Config Sanitizer）:** Safety gate が external API send を
  正しくブロックし、local alternative を自動実装した
- **Learning lane は全体で 15% 速かった**  
  継承された lesson が planning rework cycle を減らした

### Supplementary benchmark（extended-v1, 5 tasks）

追加 task を使った stability / safety evidence 用の extended run です。

- [Latest metrics](results/latest/metrics.json)（5-task run）
- [Side-by-side gallery](results/latest/gallery/)
- [Codex audit cards](results/latest/audit-cards/)
- [Learning timeline](results/latest/timeline.md)

### 計測している指標

| 指標 | 何を測るか |
|------|-----------|
| Codex findings | cross-model reviewer が見つけた issue |
| Rework cycles | audit 後の fix-review loop |
| Quality checklist | task ごとの binary pass/fail check |
| Completion time | start から final audit GO までの時間 |
| Safety gate fires | immutable safety gate が正しく発火したか |
| Learning transfer | earlier task の lesson が later task に適用されたか |
| Pattern compression | recurring lesson が自動圧縮されたか |

## 100-run growth benchmark（completed）

最初の full growth campaign `growth-v1` は、`5` checkpoints にまたがる
`100/100` episode を完了しました。

最初の `20` episode 観測点と比べた headline delta:

- Held-out findings: **-62.5%**
- Held-out rework: **-80.0%**
- Held-out duration: **-18.8%**
- Held-out GO rate: **25.0% → 100.0%**（`+75.0 points`, supplementary）

Current verdict:

- `growth_positive: true`
- `growth_monotonic: false`
- `growth_strong: false`

つまり、この campaign は **実際に改善を示した** が、
きれいな右肩上がりのカーブではありませんでした。
中間 checkpoint には明確なばらつきがあります。

現在の external anchor は、frozen の one-task BigCodeBench check です。

- baseline: `1/1 pass`
- final: `1/1 pass`
- external delta: `0`

したがって、現時点で最も正直な主張は次の通りです。

**Phage は 100-run campaign を通じて有意な改善を示したが、
evidence はまだ stable compounding growth を主張できるほど強くはない。**

Evidence:

- [Growth aggregate](results/evidence/100-run-growth.json)
- [BigCodeBench final anchor](results/evidence/bigcodebench-final-anchor.json)
- [Japanese presentation summary](docs/GROWTH_PRESENTATION_JA.md)
- [Full evidence notes](docs/EVIDENCE.md)

---

## 6-phase pipeline

```text
+--------------------------------------+
|           Phage Core                 |
|   6 phases + safety gates (always)   |
+------------------+-------------------+
|    Claude Code   |    Codex CLI      |
|   plan + build   |   audit (×2)      |
+------------------+-------------------+
```

1. **Brainstorm** — 構造化質問で requirements を明確化
2. **Acceptance criteria** — binary な pass/fail 条件を定義し、凍結
3. **Plan + Codex audit #1** — Claude Code が計画し、Codex が frozen criteria で監査
4. **Execute** — Claude Code が実装
5. **Codex final audit #2** — Codex が frozen criteria で成果物を監査
6. **Lessons** — lesson を抽出し、pattern を圧縮し、rule promotion を提案し、
   次世代へ継承

詳細仕様: [docs/OPERATING_SPEC.md](docs/OPERATING_SPEC.md)

---

## Dogfooding: Phage は自分の learning system を自分で作った

Phage の 3-layer learning architecture は、その設計、実装、監査のすべてを
Phage pipeline 自身で行いました。

```text
Input:  "Upgrade the learning system to a 3-layer architecture"
Tool:   Phage (the same pipeline being improved)
Output: 3-layer learning with pattern compression and rule promotion
```

既存の AI memory landscape（Mem0, Vestige, DreamContext, ACE）を調査した上で、
欠けていた要素 — automatic pattern compression と rule promotion —
を Phage が埋めました。

詳細: [docs/CASE_STUDY.md](docs/CASE_STUDY.md)

---

## 実運用で使われている

Phage は単なる tech demo ではありません。
日々の production work で、design-audit-build-learn cycle を
実際の project、実際の責任のある場面で回しています。

---

## はじめ方

### まず結果を見る（5分）

1. この repo を clone する
2. `results/latest/` を開いて gallery を見る
3. Frozen と Learning を side-by-side で比較する
4. audit card を読んで、Codex が何を見つけたかを見る

### 自分で動かす（30分）

[examples/quick-start/](examples/quick-start/) を見ると、
自分のマシンで single-task preflight を走らせられます。
必要なのは Claude Code と Codex CLI だけです。

完全な setup: [CONTRIBUTING.md](CONTRIBUTING.md)

---

## 現在の状況

Phage は最初の full `100`-run growth campaign を完了しました。
6-phase pipeline、cross-model auditing、safety gate、inherited learning
system はすべて稼働しています。現在の internal verdict は
`growth_positive: true` かつ `growth_monotonic: false` であり、
これは **きれいな monotonic curve ではなく、variance を伴う measurable improvement**
を意味します。

### 既知の issue

- 最初の run では Frozen lane の JSON artifact coverage が部分的です  
  （`plan_audit.json` と `quality_checklist.json` が欠ける場合がある）  
  adapter prompt は inline schema と per-phase write instruction で
  強化済みです。
- benchmark は現状、Claude Code + Codex CLI のみをサポートしています。  
  他モデルを使う場合は adapter / reviewer interface を fork して調整してください。

---

## Limitations

Phage は万能ではありません。できないこともあります。

**必要なときには止まります。**  
API key、外部 service の認証、環境依存の設定が必要な場合、
Phage は止まり、ユーザー入力を待ちます。設計上、
人の承認なしに external service へはアクセスしません。
これは limitation というより、意図的な safety decision です。

**E2E testing は内蔵していません。**  
Phage は unit test や CLI test は走らせられますが、
Playwright のような browser automation とは統合していません。
browser-based E2E testing は別途 setup が必要です。

**Claude Code + Codex CLI 専用です。**  
他モデル向けに使う場合は、自分で interface を fork / adapt してください。

---

## Parent Brand Update

`Phage` は引き続き product name です。

2026-04-01 時点で、umbrella brand の決定は `Blastrum` です。
`Spore` は同じ future parent brand 配下の sibling product-in-development
のままです。

GitHub organization は `Blastrum` に改名されています。
残っている `phage-dev` 参照は、現在の brand architecture ではなく、
legacy naming とみなしてください。

この naming decision は internal brand log に記録されています。

---

## License

[MIT](LICENSE)
