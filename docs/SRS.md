# articles-stratguard-facies
```markdown
# aeticles-stratguard-facies.md

## SRS — استراتگارد: تفسیر گواهی‌شده‌ی رخساره

### 1. Introduction
- **Purpose:** تعریف سامانه‌ای برای تفسیر رخساره از چاه‌نگار با مجموعه‌ی پیش‌بینی گواهی‌شده (conformal)، رمزگشایی محدود به گرامر چینه‌نگاری، و ارجاع خودکار موارد نامطمئن به زمین‌شناس.
- **Scope:** پردازش داده‌ی چاه‌نگار (GR، مقاومت، چگالی، نوترون) در مقیاس یک چاه، با خروجی مجموعه‌ی رخساره‌ی مجاز در هر عمق و برچسب «ارجاع به کارشناس» برای عمق‌های کم‌اطمینان.
- **Definitions:** Conformal prediction، set-constrained decoding، abstention، facies، stratigraphic grammar.

### 2. Overall Description
- **Product Functions:** آموزش مدل پایه، محاسبه‌ی مجموعه‌ی conformal، رمزگشایی توالی رخساره با قید مجموعه، محاسبه‌ی نرخ پوشش و نرخ ارجاع، رابط خروجی برای زمین‌شناس.
- **User Characteristics:** زمین‌شناس/پتروفیزیکدان با دانش پایه‌ی آمار و آشنایی با نمودار چاه.
- **Constraints:** نیازمند داده‌ی برچسب‌دار برای کالیبراسیون conformal؛ خروجی باید قابل ردیابی و شفاف باشد.
- **Assumptions:** توالی رخساره از یک گرامر چینه‌نگاری محدود (مثلاً ترتیب مجاز رخساره‌ها) پیروی می‌کند.

### 3. Specific Requirements
- **Functional:**
  - FR-01: بارگذاری داده‌ی چاه‌نگار و برچسب رخساره (فرمت CSV با ستون‌های depth, GR, RES, DEN, NEU, facies).
  - FR-02: آموزش یک طبقه‌بند پایه (مثلاً Random Forest یا MLP) با اعتبارسنجی متقابل.
  - FR-03: محاسبه‌ی امتیازهای conformal و تولید مجموعه‌ی پیش‌بینی با سطح پوشش هدف α.
  - FR-04: رمزگشایی توالی رخساره با الگوریتم Viterbi محدود به مجموعه‌های conformal و گرامر مجاز.
  - FR-05: علامت‌گذاری عمق‌هایی که اندازه‌ی مجموعه‌ی conformal از آستانه بیشتر است به‌عنوان «ارجاع به زمین‌شناس».
  - FR-06: گزارش نرخ پوشش تجربی، نرخ ارجاع، و دقت در مقایسه با طبقه‌بند پایه.
- **External Interfaces:** ورودی CSV؛ خروجی CSV با ستون‌های depth, predicted_facies, set_members, referral_flag؛ رابط خط فرمان.
- **Performance:** پردازش یک چاه ۱۰۰۰ متری با ۵ رخساره در کمتر از ۳۰ ثانیه.
- **Design Constraints:** پایتون، scikit-learn، NumPy؛ مدل باید قابل ذخیره و بارگذاری باشد.

### 4. قابلیت ثبت اختراع و نوآوری پیشنهادی
- **ارزیابی اولیه:** قابلیت ثبت اختراع **متوسط تا بالا** (همان‌طور که در سند شما اشاره شده). جستجو نشان می‌دهد conformal prediction برای رخساره در حال ظهور است، اما **ترکیب یکپارچه‌ی مجموعه‌ی conformal با رمزگشایی محدودشده و سیاست ارجاع به کارشناس** در ادبیات پتنت یافت نشد. این ترکیب می‌تواند به‌عنوان یک روش دارای گام‌های فنی مشخص ادعا شود.
- **نوآوری پیشنهادی برای SRS:** افزودن **«سیاست ارجاع تطبیقی»** که نه‌فقط بر اساس اندازه‌ی مجموعه، بلکه بر اساس **هزینه‌ی اشتباه در زمینه‌ی چینه‌نگاری** (مثلاً هزینه‌ی بالاتر برای اشتباه در مرز مخزن) تصمیم می‌گیرد. ترکیب این سیاست با قید گرامر می‌تواند ادعای «تفسیر گواهی‌شده با ارجاع آگاه از هزینه» را پشتیبانی کند.
- **اقدام لازم:** **ریپو را Private نگه دارید**، جستجوی کامل پیشینه در USPTO/EPO با کلیدواژه‌های “conformal prediction well log facies set-constrained decoding abstention”، و مشورت با وکیل ثبت اختراع پیش از هر انتشار.

---

## پیوست: کد تولید داده مصنوعی

```python
#!/usr/bin/env python3
"""تولید داده مصنوعی چاه‌نگار و رخساره برای StratGuard."""
import numpy as np
import pandas as pd
import os

def generate_well(depth_max=1000, dz=0.15, seed=42):
    rng = np.random.default_rng(seed)
    depths = np.arange(0, depth_max, dz)
    n = len(depths)

    # توالی رخساره با مارکوف ساده (۵ رخساره)
    facies_names = ["Sand", "ShalySand", "Shale", "Limestone", "Dolomite"]
    trans = np.array([
        [0.70, 0.20, 0.05, 0.03, 0.02],
        [0.20, 0.60, 0.10, 0.05, 0.05],
        [0.05, 0.15, 0.70, 0.05, 0.05],
        [0.02, 0.03, 0.05, 0.80, 0.10],
        [0.02, 0.03, 0.05, 0.10, 0.80],
    ])
    facies = np.zeros(n, dtype=int)
    facies[0] = rng.integers(0, 5)
    for i in range(1, n):
        facies[i] = rng.choice(5, p=trans[facies[i - 1]])

    # پارامترهای پاسخ چاه‌نگار برای هر رخساره: (میانگین، انحراف معیار)
    params = {
        "GR":  [(30, 8),   (55, 10), (120, 15), (25, 6),   (35, 7)],
        "RES": [(80, 20),  (40, 15), (8, 3),    (200, 60), (150, 50)],
        "DEN": [(2.30, 0.05), (2.40, 0.07), (2.50, 0.08), (2.65, 0.06), (2.75, 0.07)],
        "NEU": [(0.25, 0.04), (0.30, 0.05), (0.40, 0.06), (0.15, 0.03), (0.10, 0.03)],
    }
    data = {"depth": depths, "facies": [facies_names[f] for f in facies]}
    for log, vals in params.items():
        base = np.array([vals[f][0] for f in facies])
        noise = np.array([rng.normal(0, vals[f][1]) for f in facies])
        data[log] = base + noise
    return pd.DataFrame(data)

if __name__ == "__main__":
    out_dir = "data/stratguard"
    os.makedirs(out_dir, exist_ok=True)
    for i, seed in enumerate([1, 2, 3, 4, 5]):
        df = generate_well(seed=seed * 100 + i)
        df.to_csv(f"{out_dir}/well_{i + 1}.csv", index=False)
    print(f"۵ چاه مصنوعی در {out_dir} تولید شد.")
