# Phage 100-run 成長ベンチ 日本語要約

## 結論

`growth-v1` は **100/100 完走** しました。

現時点の結論は次の通りです。

- **成長は出ている**
- ただし **きれいな右肩上がりではない**
- 外部アンカーは完了したが **before/after の上積みはまだ出ていない**

つまり、いま言える最も正確な表現は:

> **Phage は 100-run の内部ベンチで有意な改善を示したが、改善曲線にはばらつきがあり、外部アンカーでの追加改善はまだ確認されていない。**

## 100-run の最終数字

出典:

- `results/evidence/100-run-growth.json`

この 5 点は **5回しか試していない** という意味ではありません。
Phage は **100 episode** を連続実行しており、数字はその途中を
**20 episode ごと**に観測したものです。

- 20 episodes 完了時点
- 40 episodes 完了時点
- 60 episodes 完了時点
- 80 episodes 完了時点
- 100 episodes 完了時点

つまり、下の変化は **20 episode 時点 -> 100 episode 時点** の比較です。

20 episodes -> 100 episodes の変化:

- Held-out GO rate: `25.0% -> 100.0%`
  - **+75.0 points**
- Avg findings: `4.0 -> 1.5`
  - **-62.5%**
- Avg rework: `1.0 -> 0.2`
  - **-80.0%**
- Avg duration: `676.5s -> 549.6s`
  - **-18.8%**

最終判定:

- `operational_success: true`
- `growth_positive: true`
- `growth_monotonic: false`
- `growth_strong: false`

## どう読むべきか

良い点:

- 最終 checkpoint では held-out 成績がかなり改善した
- findings, rework, duration は最初より良くなった
- lesson の蓄積と再利用は大量に起きている
  - `episode_lessons: 267`
  - `compressed_patterns: 9`
  - `lesson_reuse_events: 99`

慎重に見るべき点:

- 20 episode ごとの観測点では上下がある
- 途中で GO rate が下がる区間もある
- そのため **安定した右肩上がり** とは言えない

## 外部アンカー

出典:

- `results/evidence/bigcodebench-final-anchor.json`

現在の外部アンカーは `BigCodeBench/19` です。

- baseline: `1/1 pass`
- final: `1/1 pass`
- 差分: `0`

つまり、

- 外部ベンチで **落ちてはいない**
- ただし **外部ベンチで伸びた証明もまだない**

このため `growth_strong` は `false` のままです。

## 中学生向けの一言

Phage は、

- 前のテストの反省をノートにためて
- 似た問題ではそのノートを使い
- 最後の方ではかなり点が良くなった

ところまでは言えます。

でも、

- 毎回きれいに上がったわけではない
- 外部の別テストで「前より伸びた」とまではまだ言えない

ので、今の正しいまとめは:

> **成長した。ただし、まだ“安定して進化する”と断言する段階ではない。**
