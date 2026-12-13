# FastComposer baseline benchmark

**Rohan Dhillon · Token-Gain Scheduling · November 28, 2026**

We updated FastComposer for Diffusers 0.43, integrated the pretrained SD 1.5 LCM-LoRA adapter, and ran the four baseline families on MIT Engaging. Slurm array `30905294` completed all 48 shards on RTX A6000 GPUs. The full sweep produced **34,515 images** across 13 configurations, with **2,655 matched cases** and zero file or metadata validation errors per configuration.

## What we did

- Loaded the released FastComposer U-Net, text encoder, CLIP vision encoder, and post-fusion module. All baselines used the same frozen FastComposer weights and the original SD 1.5 VAE. The two LCM-LoRA families additionally used the pretrained LCM adapter.
- Used a common denoising loop to control the scheduler, classifier-free guidance (CFG), and the delay before identity conditioning. Original FastComposer began with 11 text-only U-Net calls. For the shorter schedules, we rounded `11 × requested steps / 50` to the nearest integer. Guided and unguided LCM used the same delay at each step count.
- Built a benchmark manifest with 450 single-subject cases (15 subjects × 30 prompts) and 2,205 two-subject cases (105 pairs × 21 prompts) using the upstream FastComposer evaluation references. We matched the prompt, reference images, and initial noise across configurations using seed 42. Each image was 512 × 512.
- Ran single- and two-subject smoke cases on L40S and RTX A6000 GPUs, then ran the full sweep on RTX A6000 GPUs at batch size one in FP16. We checked every expected configuration, case ID, and seed against the recorded metadata and checked the format and dimensions of each PNG. The output records retain 83 safety flags.

[Setup and reproducibility](../../README.md) · [Configuration matrix](../../tgs/config.py) · [Benchmarked code revision](https://github.com/rohanhdhillon/fastcomposer-baselines/tree/105c55d990c88525a6dbded99fb84e8bfc2e1c0a)

## Baselines and results

| Proposal baseline | Scheduler | Requested steps | CFG scale | Text-only calls |
|---|---|---|---|---|
| (a) Original FastComposer | PNDM | 50 | 5 | 11 |
| (b) FastComposer with DPM-Solver++ | Second-order multistep DPM-Solver++ | 10, 15, 20 | 5 | 2, 3, 4 |
| (c) FastComposer with LCM-LoRA | LCM | 4, 6, 8 | Off (1.0) | 1, 1, 2 |
| (d) FastComposer with LCM-LoRA and CFG | LCM | 4, 6, 8 | 1.5 and 2.0 at each step count | 1, 1, 2 |

PNDM included an extra bootstrap call, so its 50 requested steps yielded 51 calls. Each guided call batches the conditional and unconditional branches, which count as two U-Net evaluations (NFE). Latency is synchronized wall time after warmup, from encoding loaded references through PIL conversion, including VAE decoding and the safety checker. The timed interval starts after model and scheduler setup and ends before file output. Matched speedup is the median of the per-case PNDM-to-baseline latency ratios. Peak GPU allocation is the median per-image peak allocated CUDA memory.

| Output directory | U-Net calls | NFE | Median latency (s) | P95 latency (s) | Peak GPU allocation (GiB) | Matched speedup |
|---|---:|---:|---:|---:|---:|---:|
| `a-pndm-k50-cfg5-delay11` | 51 | 102 | 1.948 | 2.198 | 3.76 | 1.00× |
| `b-dpmpp-k10-cfg5-delay2` | 10 | 20 | 0.457 | 0.528 | 3.76 | 4.26× |
| `b-dpmpp-k15-cfg5-delay3` | 15 | 30 | 0.637 | 0.683 | 3.76 | 3.06× |
| `b-dpmpp-k20-cfg5-delay4` | 20 | 40 | 0.819 | 0.884 | 3.76 | 2.38× |
| `c-lcm-k4-cfg1-delay1` | 4 | 4 | 0.301 | 0.453 | 3.89 | 6.44× |
| `c-lcm-k6-cfg1-delay1` | 6 | 6 | 0.405 | 0.599 | 3.89 | 4.78× |
| `c-lcm-k8-cfg1-delay2` | 8 | 8 | 0.509 | 0.761 | 3.89 | 3.81× |
| `d-lcm-k4-cfg1.5-delay1` | 4 | 8 | 0.323 | 0.466 | 3.89 | 6.01× |
| `d-lcm-k4-cfg2-delay1` | 4 | 8 | 0.323 | 0.425 | 3.89 | 6.01× |
| `d-lcm-k6-cfg1.5-delay1` | 6 | 12 | 0.435 | 0.581 | 3.89 | 4.46× |
| `d-lcm-k6-cfg2-delay1` | 6 | 12 | 0.435 | 0.600 | 3.89 | 4.45× |
| `d-lcm-k8-cfg1.5-delay2` | 8 | 16 | 0.549 | 0.761 | 3.89 | 3.53× |
| `d-lcm-k8-cfg2-delay2` | 8 | 16 | 0.548 | 0.747 | 3.89 | 3.53× |

Four-step LCM-LoRA without CFG was **6.44× faster on matched cases** than original FastComposer and used **4 versus 102 U-Net evaluations**. At four steps, adding CFG raised median latency from 0.301 s to 0.323 s and increased NFE from 4 to 8. Peak GPU allocation ranged from 3.76 to 3.89 GiB. The sweep establishes efficiency baselines for the Token-Gain Scheduling comparison. FaceNet identity similarity and CLIP prompt alignment are pending.

## Access the results on Engaging

Use the absolute paths below from an Engaging login node. The `~` shortcut in Rohan's commands resolves to a different home directory when teammates log in.

| What you need | Path on Engaging |
|---|---|
| Generated images and per-image JSON | `/home/rohand29/orcd/scratch/fastcomposer-tgs/runs/105c55d990c88525a6dbded99fb84e8bfc2e1c0a/all/` |
| Full case manifest | `/home/rohand29/orcd/scratch/fastcomposer-tgs/data/full.jsonl` |
| Reference JPEGs | `/home/rohand29/orcd/scratch/fastcomposer-tgs/data/refs/` |
| Per-shard Slurm logs | `/home/rohand29/GitHub/fastcomposer-baselines/logs/tgs-baselines-30905294_<shard>.log` |
| Run environment | `/home/rohand29/orcd/scratch/fastcomposer-tgs/environment.txt` if the setup script's environment export is present |

Each result sits at `<config>/<case-id>/<seed>/` and contains `image.png` and `result.json`. For example, the following prints the record and identifies the matching files for a four-step unguided LCM result.

```bash
tgs_work=/home/rohand29/orcd/scratch/fastcomposer-tgs
run="$tgs_work/runs/105c55d990c88525a6dbded99fb84e8bfc2e1c0a/all"
example="$run/c-lcm-k4-cfg1-delay1/000001-p00/42"

ls -l "$example/image.png" "$example/result.json" "$tgs_work/data/full.jsonl"
cat "$example/result.json"
```

For evaluation, join runs across configurations on `case.id` and `seed`. Use `prompt_text` for CLIP and resolve each path in `case.references` relative to the directory containing `full.jsonl`. Preserve the order of references for two-subject cases. The JSON also contains the scheduler and its settings, `unet_calls`, `nfe`, `elapsed_s`, `peak_allocated_bytes`, `gpu`, and `safety_flag`.

If a teammate gets a permission error, ask Rohan for a copy in the team's shared Engaging directory. The evaluation handoff needs the complete `all/` tree, `data/full.jsonl`, and `data/refs/` with their relative paths preserved. The benchmark images and logs are stored on Engaging.
