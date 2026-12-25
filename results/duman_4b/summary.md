# duman_4b

```
{
 "run": "duman_4b",
 "data": "train",
 "model": "Qwen/Qwen3.5-4B",
 "mode": "think",
 "greedy": false,
 "n": 1,
 "quantization": null,
 "image": true,
 "text": true,
 "max_tokens": 16384,
 "questions": 5,
 "seconds": 223,
 "truncated": 1
}
```

## Genel

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| tüm sorular | 5 | 2 | 40.0% | 1.5 | 1 |
| resmi 5 (seçmeli hariç) | 5 | 2 | 40.0% | 1.5 | 1 |

## Yıl

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2007 | 1 | 0 | 0.0% | -0.25 | 0 |
| 2012 | 1 | 1 | 100.0% | 1.0 | 0 |
| 2013 | 1 | 0 | 0.0% | 0.0 | 1 |
| 2016 | 1 | 0 | 0.0% | -0.25 | 0 |
| 2021 | 1 | 1 | 100.0% | 1.0 | 0 |

## Test

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| matematik | 1 | 1 | 100.0% | 1.0 | 0 |
| sosyal | 2 | 0 | 0.0% | -0.5 | 0 |
| turkce | 2 | 1 | 50.0% | 1.0 | 1 |

## Alt ders

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| Coğrafya | 2 | 0 | 0.0% | -0.5 | 0 |
| Temel Matematik | 1 | 1 | 100.0% | 1.0 | 0 |
| Türkçe | 2 | 1 | 50.0% | 1.0 | 1 |

## Görsel grubu

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| convertible | 2 | 0 | 0.0% | -0.5 | 0 |
| image_required | 1 | 1 | 100.0% | 1.0 | 0 |
| text_only | 2 | 1 | 50.0% | 1.0 | 1 |

## Yıl / test (resmi sorular)

| | n | doğru | doğruluk | net | cevapsız |
|---|---|---|---|---|---|
| 2007/sosyal | 1 | 0 | 0.0% | -0.25 | 0 |
| 2012/turkce | 1 | 1 | 100.0% | 1.0 | 0 |
| 2013/turkce | 1 | 0 | 0.0% | 0.0 | 1 |
| 2016/sosyal | 1 | 0 | 0.0% | -0.25 | 0 |
| 2021/matematik | 1 | 1 | 100.0% | 1.0 | 0 |
