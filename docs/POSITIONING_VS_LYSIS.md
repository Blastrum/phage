# Phage vs Lysis ポジショニング案

## 目的

このメモは、Phage を公開するときに **既存の Lysis とどう差を見せるか**
を整理するための下書きです。

## 前提

このメモは **Phage 側で検証済みの事実** を中心に書いています。
Lysis 側の公開 README / docs は、この作業時点ではローカルで確認できていません。

そのため、

- **Phage の事実として言えること**
- **Lysis に対して安全に差別化できる言い方**

に絞っています。

## Phage 側で事実として言えること

Phage については、少なくとも次が確認済みです。

### 1. 実行エンジンである

Phage は分析補助ではなく、

`Requirement → Design → Audit → Build → Audit → Learn → Ship`

のループを回す **execution engine** です。

### 2. クロスモデル監査が構造に入っている

- Claude Code が plan/build
- Codex が audit

という役割分離があり、しかも監査回数は **2回に固定**されています。

### 3. 安全ゲートが固定で入っている

6つの immutable safety gates があり、これは benchmark の中でも実際に作動しています。

### 4. 学習の継承を benchmark で測っている

Phage は「学ぶ」と言うだけではなく、

- mandatory-4 baseline
- 100-run growth benchmark
- BigCodeBench external anchor

という **測定系** を公開できます。

### 5. 公開可能な evidence がある

- `results/evidence/mandatory-4-baseline.json`
- `results/evidence/100-run-growth.json`
- `results/evidence/bigcodebench-final-anchor.json`

があり、数値で説明できます。

## 安全な差別化の軸

Lysis を未確認のまま「こちらの方が上」と言うのは危険です。
代わりに、Phage は次の軸で差別化するのが安全です。

### 軸1. Analysis ではなく execution

推奨表現:

> **If Lysis helps you think, Phage helps you ship.**

日本語:

> **Lysis が思考や整理の層なら、Phage は監査付きで完成物まで進める実行層。**

これは Lysis の内部を断定せず、Phage の役割を前に出せます。

### 軸2. 単発応答ではなく audited loop

推奨表現:

> **Phage is not just an agent wrapper. It is an audited build loop.**

日本語:

> **Phage は単なる AI ラッパーではなく、監査を内蔵した build loop。**

### 軸3. “学ぶ” ではなく “測って見せる”

推奨表現:

> **Phage publishes benchmark evidence for inherited learning.**

日本語:

> **Phage は、学習継承を benchmark の数字で見せる。**

### 軸4. 安全装置が固定されている

推奨表現:

> **Six immutable safety gates fire on every task.**

日本語:

> **6つの安全ゲートが毎回必ず発火する。**

## 公開時におすすめの見せ方

### やるべきこと

- Lysis との違いを **役割の違い** として見せる
- Phage は **execution / audit / learning evidence** を主役にする
- 「100-run 完走」「findings / rework / duration 改善」を前に出す

### 避けるべきこと

- Lysis の中身を未確認のまま断定する
- 「Phage の方が上」と直接比較する
- benchmark の揺れを隠して overclaim する

## 推奨メッセージ案

### GitHub README 用の短い差別化文

> **Phage is the audited execution engine in the stack.**
> It does not just reason about the work — it drives the work to a finished product, records lessons, and carries them forward.

### 日本語版

> **Phage は監査付きの実行エンジンです。**
> 考えるだけではなく、完成物まで進め、lesson を記録し、次に引き継ぎます。

### さらに強い表現

> **Where many agent systems describe the loop, Phage publishes the loop and its results.**

日本語:

> **多くのエージェント系がループを語る中で、Phage はループそのものと結果を公開する。**

## 現時点のおすすめ整理

公開時点では、Lysis との差分は次の形が最も安全です。

- **Lysis**: 既存ブランド / 既存の役割に従う
- **Phage**: audited execution engine with inherited learning

つまり、

> **Phage は、監査・安全・学習継承・証拠公開まで含んだ “ship layer” として出す**

のがよいです。

## 次にやると良いこと

Lysis の公開 URL または現行 README が確定したら、
このメモを **事実ベースの比較表** に更新する。

その時に埋める項目:

- tagline
- 何を完成させるプロダクトか
- 主な入力
- 主な出力
- safety の扱い
- learning の扱い
- benchmark / evidence の有無
