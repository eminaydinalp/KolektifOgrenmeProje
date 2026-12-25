# sft_zor_turkce_think_n4

```
{
 "run": "sft_zor_turkce_think_n4",
 "data": "test",
 "model": "checkpoints/sft_zor_turkce/merged",
 "mode": "think",
 "greedy": false,
 "n": 4,
 "quantization": null,
 "image": true,
 "text": true,
 "max_tokens": 32768,
 "questions": 160,
 "seconds": 2380,
 "truncated": 3
}
```

## Genel

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| tüm sorular | 160 | 120 | 75.0% | 110.0 | 0 |
| resmi 160 (seçmeli hariç) | 160 | 120 | 75.0% | 110.0 | 0 |

## Yıl

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023 | 40 | 29 | 72.5% | 26.25 | 0 |
| 2024 | 40 | 28 | 70.0% | 25.0 | 0 |
| 2025 | 40 | 31 | 77.5% | 28.75 | 0 |
| 2026 | 40 | 32 | 80.0% | 30.0 | 0 |

## Test

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| turkce | 160 | 120 | 75.0% | 110.0 | 0 |

## Alt ders

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| Türkçe | 160 | 120 | 75.0% | 110.0 | 0 |

## Görsel grubu

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| convertible | 17 | 8 | 47.1% | 5.75 | 0 |
| text_only | 143 | 112 | 78.3% | 104.25 | 0 |

## Yıl / test (resmi sorular)

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2023/turkce | 40 | 29 | 72.5% | 26.25 | 0 |
| 2024/turkce | 40 | 28 | 70.0% | 25.0 | 0 |
| 2025/turkce | 40 | 31 | 77.5% | 28.75 | 0 |
| 2026/turkce | 40 | 32 | 80.0% | 30.0 | 0 |
