# Football Over/Under Analyzer (2.5 & 3.5)

โปรแกรมวิเคราะห์ฟุตบอลตลาดสูง/ต่ำ **2.5** และ **3.5** ด้วยข้อมูลย้อนหลัง **5 นัดล่าสุด** ของแต่ละทีมตามเงื่อนไข:
- ทีมเหย้า: ใช้ 5 นัดเหย้าล่าสุด
- ทีมเยือน: ใช้ 5 นัดเยือนล่าสุด

## โครงสร้างไฟล์

- `main.py`
- `data_fetcher.py`
- `analyzer.py`
- `model.py`
- `requirements.txt`
- `README.md`

## คุณสมบัติ

1. ดึงข้อมูลจาก API (API-Football)
2. วิเคราะห์ฟอร์มเหย้า/เยือน 5 นัดล่าสุด
3. คำนวณค่าเฉลี่ยยิงได้/เสีย/รวม
4. คำนวณค่า λ:
   - `λ_home = เกมรุกทีมเหย้า + เกมรับทีมเยือน`
   - `λ_away = เกมรุกทีมเยือน + เกมรับทีมเหย้า`
5. ใช้ Poisson Distribution คำนวณความน่าจะเป็นประตูรวม 0–6
6. คำนวณความน่าจะเป็น:
   - Over 2.5 / Under 2.5
   - Over 3.5 / Under 3.5
7. ให้คำแนะนำ Over หรือ Under
8. คำนวณ Edge ได้เมื่อมีราคาตลาด (decimal odds)
9. มีการจัดการ error จาก API และ input

---

## ติดตั้ง

```bash
pip install -r requirements.txt
```

## วิธีใช้งาน

### โหมดใช้งานจริงผ่าน API

ต้องมี API key จาก API-Football และตั้งค่าเป็น environment variable:

```bash
export API_FOOTBALL_KEY="your_api_key"
python main.py "Arsenal" "Chelsea"
```

หรือส่ง key ผ่าน argument:

```bash
python main.py "Arsenal" "Chelsea" --api-key "your_api_key"
```

### ใส่ราคาตลาดเพื่อคำนวณ Edge

```bash
python main.py "Arsenal" "Chelsea" \
  --api-key "your_api_key" \
  --market-over25 1.95 \
  --market-under25 1.85 \
  --market-over35 2.60 \
  --market-under35 1.52
```

### โหมด Demo (รันได้ทันทีโดยไม่ใช้ API key)

```bash
python main.py "Team A" "Team B" --demo
```

> โหมด Demo มีไว้ทดสอบ flow ของโปรแกรมในเครื่องทันที

---

## สูตรที่ใช้

- จากฟอร์ม 5 นัดล่าสุด (เหย้า/เยือน):
  - `avg_scored`
  - `avg_conceded`
  - `avg_total_goals`

- ค่า λ:
  - `λ_home = home_avg_scored + away_avg_conceded`
  - `λ_away = away_avg_scored + home_avg_conceded`
  - `λ_total = λ_home + λ_away`

- Poisson สำหรับประตูรวม `k` ลูก:
  - `P(X=k) = e^(-λ_total) * λ_total^k / k!`

- ความน่าจะเป็นตลาด:
  - `Under 2.5 = P(0)+P(1)+P(2)`
  - `Over 2.5 = 1 - Under 2.5`
  - `Under 3.5 = P(0)+P(1)+P(2)+P(3)`
  - `Over 3.5 = 1 - Under 3.5`

- Edge (เมื่อมีราคา):
  - `implied_prob = 1 / decimal_odds`
  - `edge = model_prob - implied_prob`

---

## หมายเหตุ

- หาก API key ไม่ถูกต้อง หรือทีมไม่พบ ระบบจะแจ้งข้อผิดพลาดชัดเจน
- หากข้อมูลไม่พอ 5 นัดตาม venue ที่ต้องการ ระบบจะแจ้ง error
