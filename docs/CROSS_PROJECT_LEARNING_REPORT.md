# Phage → Lysis 情報連携レポート
## 学習蓄積ベンチマークの知見共有

**作成日**: 2026-04-06
**作成元**: Phage SWE-bench外部ベンチマーク (C:\dev\twopass, branch: expanded-benchmark)
**宛先**: Lysisベンチマーク担当

---

## 1. Phageで確認できたこと

### 1-1. Cross-model audit (Stage 2: 50問)

**結果**: D(Phage) 82.0% > C(Self-Audit) 80.0% > B(Codex Solo) 76.0% > A(CC Solo) 74.0%

**確認できた事実**:
- Codexによるcross-model auditはself-auditより品質が高い（条件付き85.4% vs 81.6%）
- D salvage over C: 3問（Cが失敗した問題をDが救出）
- D harm vs C: 2問（Cが成功した問題をDが壊した）
- Net effect: +1問（+2pp）

**Lysisへの示唆**:
Lysisも同じcross-model audit構造。Part A (GO 3/3) でreviewer品質は確認済み。
Phage Stage 2はE2Eでこの構造が機能することを50問規模で実証した。
Lysisの「reviewer TPR +12.5pp」とPhageの「E2E +2pp」は同じ仕組みの異なる測定面。

### 1-2. Audit-skip最適化

**実装**: Step 1（実装）でテストが全通過した場合、audit+repairをスキップ。
**効果**: 不要なauditを省き、速度向上（簡単な問題で30分→2-4分）。
**副作用**: Dの「harm」の一部はauditが余計な修正を入れたケース。audit-skipで軽減。

**Lysisへの示唆**:
Lysisのレビューでも「問題がない場合にGO即出し」は速度と品質のトレードオフ。
検討の価値あり。

---

## 2. 学習蓄積で確認できなかったこと（最重要）

### 2-1. Stage 4 v1: リポ別グループ（15問, null result）

| グループ | Frozen | Learning | Delta |
|----------|--------|----------|-------|
| Django (5問) | 80% | 80% | 0pp |
| Sympy (5問) | 0% | 0% | 0pp |
| Sphinx (5問) | 100% | 100% | 0pp |
| **合計** | **60%** | **60%** | **0pp** |

**失敗原因の分析**:

1. **天井効果**: Sphinx 5/5全問正解。学習の改善余地なし
2. **床効果**: Sympy 0/5全問失敗。テストランナーの起動失敗が原因で、コード品質以前の問題。教訓が「テストファイルを確認しろ」系に偏り、コード品質の教訓が蓄積されない
3. **グループ内のパターン不一致**: Django 5問はそれぞれ異なるバグ種類。1問目の教訓が2問目に転用できない

### 2-2. Stage 4 v2: パターン統一グループ（3問パイロット, null result）

「入力の境界値/特殊値の処理漏れ」で統一した3問（全てDjango）。

| タスク | Frozen | Learning |
|--------|--------|----------|
| django-11163 (空リスト) | PASS | PASS |
| django-11451 (None入力) | PASS | PASS |
| django-10999 (負の値) | PASS | PASS |

**失敗原因**: 問題が簡単すぎた。3問ともStep 1で一発合格→audit-skip。
学習が効くには「Frozenで失敗する問題」が必要だが、選んだ問題が全てFrozen PASSだった。

### 2-3. 根本的なジレンマ

```
簡単な問題 → 両方PASS（天井効果）→ 学習効果測定不可
難しい問題 → 両方FAIL（床効果）→ 学習効果測定不可
ちょうどいい問題 → 事前に判定できない
```

SWE-benchの問題は**1問1問が独立した別のバグ**であり、前の問題の教訓が次に
直接転用できるケースが稀。これはSWE-benchの設計意図（個別問題の解決能力測定）
と学習蓄積の仮説（繰り返しパターンからの改善）のミスマッチ。

---

## 3. Lysisが直面している同じ課題

Lysisベンチマーク Part B v1 / Part C で報告されている問題:

| Lysis | Phage | 共通パターン |
|-------|-------|-------------|
| Part B v1: OWASPコーパスが簡単すぎ | Stage 4 v2: Django問題が簡単すぎ | **天井効果** |
| Part C: Opus 4.6が最初から安全に書く | Stage 4 v1: Sphinx 100% | **フロンティアモデル天井** |
| Part B v2: 合成コーパスで+12.5pp | (Phageでは未実施) | **合成データで解決** |

**重要な気づき**: Lysisの Part B v2（合成コーパス）は正しいアプローチだった。
Phageも同じ方向に進むべき。

---

## 4. 次の検証計画（Phage + Lysis共通）

### 案: 公開スタイルガイド × LLM生成違反コードベンチマーク

**仮説**: 「異なるタスクでも同じカテゴリの失敗パターンが繰り返されるとき、
学習レーンは3問目以降でそのパターンを回避できる」

**設計**:
1. 公開スタイルガイド（Google Python Style Guide等）からルール10個を抽出
2. **Phageとは別のLLM**（GPT-4o等）が各ルールに違反するコードを5個生成
3. Frozen vs Learning で「何問目から違反を自動検出/回避できるか」を測定
4. 全データ・全ルール・全コードを公開

**お手盛り防止策**:

| 批判ポイント | 対策 |
|------------|------|
| ルールが恣意的 | 公開スタイルガイドから取得 |
| テストケースが恣意的 | 別LLMが自動生成 |
| 採点が恣意的 | ルール違反の有無は機械的に判定可能 |
| 再現不可能 | 全コード・全ルール・全生成プロンプトを公開 |

### Phage/Lysis共通で使える理由

- Phage: Phase 5のCanonical Pattern Taxonomy（25カテゴリ）で教訓を蓄積
- Lysis: overlay rulesで同じ仕組みのreviewer側バージョン

**同じベンチマークを両製品で走らせれば、結果の比較ができる。**

### 実装の優先順位

1. **Phage Stage 2結果を正式レポートとして確定** — D:82%のcross-model audit効果
2. **Stage 4をnull resultとして正直に報告** — 学習はSWE-bench規模では検出不可
3. **スタイルガイドベンチマークを設計** — Phage/Lysis共通
4. **Lysis側で先にパイロット** — Part B v2の合成コーパス基盤を再利用できるため

---

## 5. 技術的な実装メモ

### 学習閾値の変更

phage.md Phase 5-3 を変更済み:
- **旧**: 3回同じカテゴリ → パターン圧縮
- **新**: 2回同じカテゴリ → パターン圧縮（デフォルト）

理由: ベンチマーク規模（5問/グループ）では3回の閾値だと効果が出る前に
グループが終わる。製品版もデフォルト2回とし、設定で3回に変更可能とする。

**Lysisへの推奨**: overlay rules の圧縮閾値も同様に2回デフォルトを検討。

### Canonical Pattern Taxonomy

phage.md Phase 5に定義済みの25カテゴリ:
```
input-validation/{boundary, type-coercion, format}
error-handling/{silent-failure, wrong-exception, missing-rollback}
test/{missing-edge-case, wrong-assertion, missing-regression}
logic/{off-by-one, wrong-condition, missing-branch}
api/{breaking-change, wrong-default, missing-validation}
concurrency/{race-condition, deadlock}
performance/{n-plus-one, unnecessary-work}
compatibility/{version-mismatch, platform-specific}
refactor/{incomplete-rename, stale-import}
plan/{underspecified-output, missed-dependency}
```

**Lysisへの推奨**: Lysisのfingerprintシステムをこのtaxonomyに合わせると、
Phageの教訓とLysisの検出ルールが相互参照可能になる。

### ベンチマーク基盤コード

再利用可能なファイル（C:\dev\twopass\benchmark\external\harness\）:
- `learning_run.py` — Frozen vs Learning 2レーン逐次実行
- `generate_learning_chart.py` — SVG学習曲線可視化
- `select_stage4_tasks.py` / `select_stage4v2_tasks.py` — タスク選定

---

## 6. Lysis → Phage 知見 (2026-04-06 追記)

Lysisベンチマーク側から提供された5つの知見:

| # | 知見 | Phageへの影響 |
|---|------|-------------|
| 1 | **合成コーパスで天井効果を突破できる** — SWE-benchの「難易度事前判定不能」問題を回避。Part B v2で実証済み | Phage Stage 4の根本的解決策。合成データに切り替える |
| 2 | **baseline 50-70%帯を狙え** — ファミリ別分析でTOCTOU(+60pp)が最大効果。100%ファミリは測定不能 | タスク難易度の選定基準が明確に。Frozen正答率50-70%の問題を選ぶ |
| 3 | **FPR=0は維持できる** — overlay追加で誤検出が増えない | Phageのaudit harm(2件)はoverlayの問題ではなくaudit品質の問題。学習追加は安全 |
| 4 | **writer側はフロンティアモデルで測れない** — 両PJ共通の確定結論 | reviewer側(検出)の学習効果を先に検証すべき。writer側は後回し |
| 5 | **ハーネスコード再利用可能** — `run_partb_v2.sh` + `score_partb_v2.py` | スタイルガイドBMの採点基盤として転用 |

### 合意した次のアクション

1. **スタイルガイドベンチマーク** — 閾値2回で実施
2. **Lysis側でパイロット先行** → 結果をPhageに共有
3. baseline 50-70%帯の合成コーパスを設計

---

## 7. まとめ

| 項目 | Phageの結論 | Lysisの結論 | 次のアクション |
|------|------------|------------|--------------|
| Cross-model audit | E2E +2pp確認 | Part A GO (3/3) | 確定。追加不要 |
| 学習→reviewer検出 | 未測定 | TPR +12.5pp (Part B v2) | スタイルガイドBMで再検証 |
| 学習→writerコード | 未測定 | NEUTRAL (Part C) | **フロンティアモデルでは測定不可（両PJ共通結論）** |
| 学習蓄積 (SWE-bench) | null result | N/A | SWE-benchでは測れない（確定） |
| 天井効果対策 | 問題選定が鍵 | 合成コーパスで解決 | **合成 + baseline 50-70%帯** |
| 閾値 | 2回(デフォルト) | 2回で実施 | 統一済み |
| fingerprint | 25カテゴリ | 27種正規化済 | taxonomy統一を推奨 |
| ハーネス共有 | learning_run.py | run_partb_v2.sh | **スタイルガイドBMで統合** |
