# Connectivity measurements

INTEL(R) XEON(R) PLATINUM 8573C · Linux-6.18.64-x86_64-with-glibc2.41 · Python 3.12.14

Hash seed 42 · 3 runs per case · 20 s timeout per process

Medians for complete sets only. Speedup compares component time.

| File | Users | Edges | Algorithm | Completed | Parse (ms) | Components (ms) | Peak RSS (MiB) |
|---|---:|---:|---|---|---:|---:|---:|
| test100.txt | 100 | 95 | Baseline | 3/3 | 0.1907 | 0.2235 | 12.8 |
| test100.txt | 100 | 95 | Union-Find | 3/3 | 0.1342 | 0.0881 | 12.8 |
| test1000.txt | 1,000 | 995 | Baseline | 3/3 | 1.0168 | 22.9803 | 12.9 |
| test1000.txt | 1,000 | 995 | Union-Find | 3/3 | 0.6333 | 1.0477 | 13.0 |
| test5000.txt | 5,000 | 4,978 | Baseline | 3/3 | 6.2814 | 671.4499 | 13.9 |
| test5000.txt | 5,000 | 4,978 | Union-Find | 3/3 | 3.5379 | 4.7872 | 13.9 |
| test2000000.txt | 2,000,000 | 1,990,898 | Baseline | 0/3 (1 timeout, 2 skipped) | — | — | — |
| test2000000.txt | 2,000,000 | 1,990,898 | Union-Find | 3/3 | 1085.1084 | 6584.5806 | 532.2 |

## Union-Find speedup over baseline

```text
test100.txt          █ 2.54×
test1000.txt         ██████ 21.93×
test5000.txt         ████████████████████████████████████████ 140.26×
```
