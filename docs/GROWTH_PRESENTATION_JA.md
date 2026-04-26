# Phage 100-run 成長ベンチ 公開向けサマリー

## 結論

Phage は **100 episode の内部成長ベンチ**で、最初の観測点より最後の観測点の方が明確に良くなりました。

- Held-out GO rate: **+75.0 points**
- Avg findings: **-62.5%**
- Avg rework: **-80.0%**
- Avg duration: **-18.8%**

ただし、改善は一直線ではありませんでした。途中で上下があったため、
現時点の正しい表現は **「改善は出ているが、ばらつきもある」** です。

公開向けグラフ:

![100-episode internal benchmark summary](assets/growth-100run-summary.svg)

## まず最初に伝えるべきこと

このグラフは **5回しか試していない** という意味ではありません。

Phage は **100 episode** を走らせており、下の 5 点はその途中経過を
**20 episode ごと**に観測したものです。

- 20 episodes 完了時点
- 40 episodes 完了時点
- 60 episodes 完了時点
- 80 episodes 完了時点
- 100 episodes 完了時点

つまり、

> **100回の連続実行の中で、20回ごとに成績を記録した観測点が5つある**

という読み方が正確です。

## ひと目で分かる数字

| 項目 | 値 |
|------|----|
| 総実行数 | `100 episodes` |
| Training | `80` |
| Held-out | `20` |
| Checkpoints | `5` |
| Claude runs | `100` |
| Codex audits | `200` |
| 総所要時間 | `62,280秒` |

## 成長の見え方

### 1. Held-out GO rate

高いほど良い指標です。

```mermaid
xychart-beta
    title "Held-out GO Rate across 100 Episodes"
    x-axis "Completed episodes" [20, 40, 60, 80, 100]
    y-axis "GO rate (%)" 0 --> 100
    line [25.0, 75.0, 50.0, 25.0, 100.0]
```

読み方:

- 20 episode 時点では `25%`
- 100 episode 時点では `100%`
- 途中で揺れたが、最後は大きく改善

### 2. Avg findings

低いほど良い指標です。レビューで見つかった問題の数を表します。

```mermaid
xychart-beta
    title "Average Findings across 100 Episodes"
    x-axis "Completed episodes" [20, 40, 60, 80, 100]
    y-axis "Findings" 0 --> 5
    line [4.0, 4.0, 3.2, 3.8, 1.5]
```

読み方:

- 前半では `4.0` 前後
- 最後は `1.5`
- 最終的に問題数はかなり減少

### 3. Avg rework

低いほど良い指標です。やり直し回数の平均を表します。

```mermaid
xychart-beta
    title "Average Rework across 100 Episodes"
    x-axis "Completed episodes" [20, 40, 60, 80, 100]
    y-axis "Rework" 0 --> 1.5
    line [1.0, 0.8, 1.2, 1.0, 0.2]
```

読み方:

- 中盤で一度悪化
- ただし最後は `0.2`
- 最終的には手戻りが大きく減った

### 4. Avg duration

低いほど良い指標です。1 task あたりの平均時間です。

```mermaid
xychart-beta
    title "Average Duration across 100 Episodes"
    x-axis "Completed episodes" [20, 40, 60, 80, 100]
    y-axis "Seconds" 500 --> 750
    line [676.5, 659.4, 677.9, 713.7, 549.6]
```

読み方:

- 中盤では少し遅くなった区間もある
- 最後は `549.6秒`
- 最初より `18.8%` 短縮

## 一言でどう説明するか

公開向けに最も正確なのは次の表現です。

> **Phage は 100 episode の内部成長ベンチで明確な改善を示した。**
> **ただし改善曲線にはばらつきがあり、まだ安定した右肩上がりとは言わない。**

## 外部アンカーの位置づけ

外部アンカーは `BigCodeBench/19` で実施済みです。

- baseline: `1/1 pass`
- final: `1/1 pass`
- 差分: `0`

つまり、

- 外部ベンチで落ちてはいない
- ただし、外部ベンチでの before/after 上積みはまだ出ていない

このため、現時点の final verdict は次の通りです。

- `growth_positive: true`
- `growth_monotonic: false`
- `growth_strong: false`

## 公開時のおすすめ表現

### 見出し

**100-run internal benchmark completed**

### サブ見出し

**Measured improvement across 100 episodes, with variance across checkpoints**

### 日本語の短い言い換え

**100回の連続実行で改善を確認。途中の揺れはあるが、最終成績は明確に向上。**

## 出典

- `results/evidence/100-run-growth.json`
- `results/evidence/bigcodebench-final-anchor.json`
- `results/runs/growth-v1/readme-summary.md`
