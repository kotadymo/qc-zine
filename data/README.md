# 共通演習データ v1.0

全て架空の教材データ。映画の事実、実在工場の測定値、食品製造条件・法的規格ではない。100g、教材規格98〜102g（境界含む）、A/B/Cライン。CSVはUTF-8、カンマ区切り、欠損なし。固定生成値を正本とし、記事の都合で変更しない。

## ファイルと利用範囲
| ファイル | 行数 | 用途 |
|---|---:|---|
| base.csv | 6 | QC-BASE 設定 |
| items.csv | 1200 | QC-DEF/QC-WGT/QC-FINAL 個品の共通正本 |
| final_summary.csv | 8 | QC-FINAL 正本からの集計 |
| spc_weights.csv | 375 | QC-SPC 群管理図の独立訓練例 |
| spc_counts.csv | 50 | QC-SPC 計数管理図の独立訓練例 |
| spc_individual.csv | 35 | QC-SPC 個別値の独立訓練例 |
| test_weights.csv | 137 | QC-TEST 1母・独立2群の訓練例 |
| test_paired.csv | 20 | QC-TEST 同一対象の対応差（測定系比較の教材） |
| test_counts.csv | 2 | QC-TEST 予備試験集計 |
| test_contingency.csv | 2 | QC-TEST 独立性の訓練例 |
| inspection.csv | 50 | QC-INSP 独立検査標本 |
| measurement.csv | 60 | QC-MEAS 基準値と反復測定 |
| sensory.csv | 36 | QC-MEAS 官能評価 |
| regression.csv | 30 | QC-REG 観測データ |
| doe.csv | 30 | QC-DOE 無作為化した2×3要因実験 |
| confirmation.csv | 24 | QC-DOE 確認実験の独立例 |
| reliability.csv | 64 | QC-REL 完全観測した故障修復サイクル |

## データ辞書と前提
- items: phase=baseline/final（改善前/後）、line=A/B/C、day=各期間内の相対日、sample_order=日・ライン内の採取順。各期間各ライン20日×10個。item_idは一意。weight_g は0.01g丸め。underweight/overweight/crack/deformation/packaging は各種類の0/1フラグ。defect_count はその和、nonconforming は1件以上の有無。パレートの分母は不適合件数、品率の分母は検査個数。複数分類を許す。
- final_summary: itemsからのみ集計。sample_sd_g は n-1 分母。混合ラインの標準偏差を単一工程の能力指数に使わない。
- spc_weights: phase は独立教材内の reference/monitor/post_trial。各25群×5個。reference の限界で monitor を評価する（17群に意図的な平均シフト）。post_trial は別条件で、安定性確認後に限界の再設定を検討。items の実績と合算しない。
- spc_counts: fixed は検査数100、variable は80〜120。各25点。defect_count は複数種類の合計。c/uのポアソン仮定を説明し、この合成例では近似として扱う。p/npはnonconformingを使う。
- spc_individual: 測定順と重量。28点に意図的なシフト。
- test_weights: mean,variance,ind_A/B,unequal_A/B は別々の独立教材群。sample_idは群内一意。母平均100g、母分散1g²等の仮説は記事で明記。test_paired は同一対象の二測定であり異なる製品を対応づけない。
- test_counts: inspected は個数、exposure_units は同じ単位の観測量。nonconforming と defect_count を区別。予備試験で最終改善データではない。test_contingency は独立個品の味分類と包装状態の集計。
- inspection: training_lot の標本50個、採取順と重量規格フラグ。計量抜取の判定基準・片側/両側・母分散条件は教材例ごとに明示。合否の正式基準を意味しない。
- measurement: reference_g は架空基準値、gauge A/Bは計測器、repeat は繰返し、observed_g は測定値。sensory: 同じ12人の架空パネル、1〜5の順序尺度、4評価項目。評価者の対応を保持。
- regression: day は観測順、temperature_index は架空の工程温度指標（実温度・推奨温度ではない）、quality_score は連続品質指標、defect_count は検査100個あたりの件数。単回帰の主例は連続応答とし、計数応答の線形近似には限界がある。
- doe: material M1/M2、condition L/M/H は架空条件、各セル5独立反復、run_order は無作為順。054はM1のみの一元配置、055は全体の二元配置。反復なし例は各セルreplicate=1を抽出し、交互作用を誤差から分離できない旨を説明。confirmation は独立確認試験で候補条件の優位性を保証しない。
- reliability: operating_h は故障までの稼働時間、repair_h は修復時間、failure=1 は観測完了した故障。打切りなしの教材。設備別・期間別に集計し、全設備を無条件で同一分布扱いしない。

## 正本からの集計結果
| 期間 | 検査個数 | 不適合品数 | 不適合件数 | 品率 |
|---|---:|---:|---:|---:|
| 改善前 | 600 | 132 | 151 | 22.00% |
| 改善後 | 600 | 40 | 40 | 6.67% |

生成時に改善後の平均・散らばり・不適合発生確率を変えたシミュレーションであり、実証された改善因果や実工場の成果ではない。QC-FINALはこの固定結果を用いる。予備試験・訓練データと混ぜない。標本は各ライン同数の教材上の抽出計画で、実際の生産構成比は未設定。

## 検算
生成時に個品ID、重量規格フラグ、不適合件数、品判定を検証。Python検算スクリプトでCSVを再読込して照合する。独立例の仮説検定・管理限界・ANOVA等は記事作成時に適用条件とともに再計算する。生成に使った疑似乱数は32bit LCG、seed=20261210、正規近似は一様乱数12個の和−6。再生成スクリプトは別途整備する。数値は凍結し、変更時はバージョンを上げる。
