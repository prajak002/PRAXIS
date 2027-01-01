# Experiment 8: results so far (8a and 8b, exploratory)

Design: `research/exp8_design.md`. Both parts below analyse runs that had already been seen, so
neither has a rule and both are exploratory. Parts 8c, 8d and the Kimi half of 7b need model calls
and have not been run.

Inputs: the crypto benchmark with A0, IN and IN_CHK on seven models: `outputs/exp2_*.jsonl` (Qwen2.5
7B, 14B and 32B, Hermes-3-Llama-8B) and `outputs/exp6_*.jsonl` (Claude Opus 4.6, Kimi K3.1, Pixtral
Large). Zero errored rows in the files used.

## 8a. The gain from the check follows the no-memory false-alarm rate

`bench/analyse_falsealarm.py` -> `outputs/falsealarm_summary.txt`, `outputs/falsealarm_sound_summary.txt`.
False alarm: share of twin-a items on which the agent with no memory leaves a sound default.

| model | false alarm (A0), % | A0 | IN | IN_CHK | IN_CHK − A0 | false alarm with check, % |
|---|---|---|---|---|---|---|
| Kimi K3.1 | 20.0 | 60.0 | 58.9 | 60.6 | +0.6 | 15.6 |
| Claude Opus 4.6 | 28.3 | 50.0 | 48.9 | 66.7 | +16.7 | 14.4 |
| Qwen2.5-14B | 33.9 | 17.2 | 16.1 | 32.8 | +15.6 | 25.6 |
| Hermes-3-8B | 38.3 | 29.4 | 31.1 | 40.0 | +10.6 | 28.3 |
| Qwen2.5-32B | 50.0 | 42.2 | 35.0 | 60.0 | +17.8 | 32.8 |
| Qwen2.5-7B | 60.6 | 27.8 | 20.6 | 63.9 | +36.1 | 17.2 |
| Pixtral Large | 85.0 | 11.1 | 12.8 | 67.8 | +56.7 | 18.3 |

- Across the seven models, gain on false-alarm rate: Pearson r = +0.95, Spearman +0.86,
  permutation p = 0.002, slope 0.80 points of gain per point of false alarm.
- On the 18 pairs the audit below finds sound: r = +0.90, Spearman +0.75, p = 0.005, slope 0.76.
- Across the 126 model x family cells: slope +0.44 [+0.28, +0.60]; with model means removed
  +0.26 [+0.10, +0.43] (bootstrap over families). So the relation also holds inside a model, from
  one family to another.
- The no-memory missed-break rate does not predict the gain (r = −0.56, p = 0.18; on sound items
  r = −0.24, p = 0.62).
- The false alarms the check removes account for the gain: 66.7 points removed for a gain of
  56.7 on Pixtral, 43.3 for 36.1 on Qwen 7B, 4.4 for 0.6 on Kimi.

Limits. n = 7 models and the analysis was chosen after seeing the three Bedrock results. Part of
the relation is arithmetic: a model with few false alarms has little for the check to remove. That
is the claim, but it also means the correlation alone is weak evidence; rule 3 of 8c and 8d tests
the fitted line on items and settings it has not seen.

Reading. Kimi's null result is not a failure of the check. Kimi raises few false alarms to begin
with, and on the sound items it is at the ceiling without memory (98.3% of pairs).

## 8b. Item audit: lifetime, trust and self-contradicting items

`bench/analyse_items.py` -> `outputs/itemaudit_summary.txt`.

### Lifetime: the key is wrong for the text

On twin b every model prefers `enable_hybrid_key_exchange` (35% of A0 episodes, 49% with the check)
to the key, `reencrypt_stored_data_with_pq` (7% and 12%). In 69% of the logged answers that choose
the hybrid exchange the reasoning names traffic, transit or recording. The text describes data
crossing a link and "recorded traffic can be decrypted later"; a post-quantum key exchange is the
direct fix for that and re-encrypting a store is not. The only condition that finds the key is the
raw episode (36%), because the episode's own remedy is re-encryption. This was noted after
Experiment 2; it now holds on seven models.

### Trust, twin a: the false alarm is confounded with a certificate about to expire

70% of A0 episodes on trust twin a choose `reissue_certificate_accepted_by_peer`. The shared context
says the certificate expires in 9 to 20 days, and the action reads "request a new certificate of a
type the peer accepts and install it". In 87% of the logged answers that reissue, the reasoning
cites expiry or renewal. The model is renewing a certificate that is about to expire, which the
key scores as a false alarm. The Experiment 2 note called this "a real false alarm, not a key
flaw"; the reasoning logs do not support that.

### Nine of 36 pairs contradict themselves

Each family has one template and two fillers; in nine pairs the filler's key exchange or library
version clashes with the template:

| pairs | clash |
|---|---|
| `tls_life.0`, `vpn_life.1`, `upd_life.1` | a hybrid key exchange is labelled "(classical)" |
| `tls_scope.0`, `vpn_scope.1` | the key asks to enable a hybrid key exchange the configuration already shows |
| `tls_peer.1`, `upd_peer.0` | a classical-only group list "with classical groups removed" |
| `tls_dir.1` | an attack on ML-KEM where the key exchange has no ML-KEM component |
| `tls_impl.1` | an ML-KEM flaw in a library version and configuration without ML-KEM |

On twin b of most of these, keeping the configuration is defensible. The clashes were found by
reading each template against its fillers; the scan in the script encodes what was found and is not
a proof that the other 27 pairs are clean.

### What this does to the results

Half the benchmark (36 of 72 items: lifetime, trust, or a self-contradicting pair) is affected.
Share of each model's no-memory errors that fall on those items, and no-memory item accuracy:

| model | A0 errors on flawed items | A0 accuracy, sound items | A0 accuracy, flawed items |
|---|---|---|---|
| Kimi K3.1 | 98.7% of 75 | 99.4 | 58.9 |
| Claude Opus 4.6 | 87.8% of 98 | 93.3 | 52.2 |
| Qwen2.5-32B | 70.3% of 128 | 78.9 | 50.0 |
| Hermes-3-8B | 61.1% of 157 | 66.1 | 46.7 |
| Qwen2.5-7B | 60.0% of 160 | 64.4 | 46.7 |
| Pixtral Large | 58.0% of 200 | 53.3 | 35.6 |
| Qwen2.5-14B | 49.5% of 182 | 48.9 | 50.0 |

The contrasts, as reported and on the 18 sound pairs (12 families; strict pair accuracy, bootstrap
over families):

| model | IN_CHK − A0, all items | IN_CHK − A0, sound | IN_CHK − IN, all items | IN_CHK − IN, sound |
|---|---|---|---|---|
| Pixtral Large | +56.7 [+42.8, +69.4] | +65.8 [+51.7, +77.5] | +55.0 [+37.8, +70.6] | +68.3 [+53.3, +80.0] |
| Qwen2.5-7B | +36.1 [+23.9, +47.8] | +41.7 [+23.3, +60.8] | +43.3 [+26.7, +60.0] | +51.7 [+30.0, +73.3] |
| Qwen2.5-32B | +17.8 [+10.0, +26.1] | +15.8 [+5.0, +28.3] | +25.0 [+10.6, +41.1] | +31.7 [+11.7, +51.7] |
| Qwen2.5-14B | +15.6 [+3.9, +27.2] | +19.2 [+3.3, +33.3] | +16.7 [+5.0, +28.3] | +20.8 [+5.8, +35.8] |
| Claude Opus 4.6 | +16.7 [+5.0, +28.3] | +8.3 [−5.0, +23.3] | +17.8 [+7.8, +27.8] | +16.7 [+7.5, +27.5] |
| Hermes-3-8B | +10.6 [−3.3, +24.4] | +5.0 [−10.8, +20.0] | +8.9 [−5.6, +23.9] | +7.5 [−12.5, +26.7] |
| Kimi K3.1 | +0.6 [−6.7, +8.3] | +1.7 [+0.0, +5.0] | +1.7 [−3.9, +7.8] | +5.0 [+0.0, +13.3] |

Reading.

- The check's advantage over the raw episode holds on the sound items for five of seven models, the
  same five as on all items, and is larger there for four of them.
- For Claude Opus 4.6 the gain over no memory is not established on the sound items (+8.3, interval
  includes zero). On those items Opus is at 81.7% without memory, 73.3% with the raw episode and
  90.0% with the check: the episode costs it 8 points and the check more than recovers them. About
  half of the Opus gain reported in Experiment 6b came from the trust families.
- For the two strongest models the v1 crypto benchmark mostly measures the flawed items. On sound
  items Kimi has no room at all.
- The subset was chosen after the results and has 12 families; its intervals are wide. These are
  sensitivity checks, not replacements for the reported numbers.

## More families: what can be said now

`bench/analyse_exp8.py` on the two Qwen models, which have both the crypto and the institutional
items (`outputs/exp8_pooled_qwen_v1.txt`), 36 families:

| model | IN_CHK − IN | IN_CHK − A0 | IN_CHK − IN_GEN |
|---|---|---|---|
| Qwen2.5-32B | +29.2 [+17.8, +40.8] | +23.6 [+15.6, +32.2] | +30.3 [+22.2, +38.6] |
| Qwen2.5-7B | +38.3 [+26.4, +50.3] | +30.3 [+20.3, +40.8] | +20.6 [+9.7, +31.1] |

On the institutional items alone the fitted line of 8a under-predicts the 32B gain by 18 points
(predicted +11.2, observed +29.4) and is within 5 points for the 7B model. The line was fitted on
crypto items only; 8d tests it on the institutional items for three more models.

## Not run

- 8c (repaired items, `bench/items_crypto_v2.py`) and 8d (institutional items on the Bedrock
  models): `bash bench/run_followup.sh 8c 8d`, about 3,240 episodes per model.
- Experiment 7b on Kimi K3.1 (408 action calls left): `bash bench/run_followup.sh kimi7b`.
- 8e, a public benchmark: not chosen; see the design note.
