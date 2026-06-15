# 🤖 Trade Signal Bot — הוראות הפעלה

## מה הבוט עושה
מאזין לערוץ טלגרם, מזהה בעזרת Claude AI אם בוצע:
- 🟢 **LONG** — פתיחת לונג
- 🔴 **SHORT** — פתיחת שורט  
- ⬜ **CLOSE** — סגירת פוזיציה
- 💰 **TAKE_PROFIT** — לקיחת רווחים
- 🛑 **STOP_LOSS** — סטופ לוס

ואם כן — שולח לך הודעה פרטית בטלגרם עם הפרטים.

---

## התקנה (פעם אחת)

### דרישות
- Python 3.10+
- חשבון טלגרם רגיל (לא בוט)

### שלב 1 — התקן את הספריות
```bash
pip install -r requirements.txt
```

### שלב 2 — קבל Telegram API credentials
1. כנס ל https://my.telegram.org
2. לחץ על **API development tools**
3. צור App חדש (שם כלשהו)
4. שמור את `api_id` ואת `api_hash`

### שלב 3 — קבל Anthropic API Key
1. כנס ל https://console.anthropic.com
2. צור API Key חדש
3. שמור אותו

### שלב 4 — קבל את ה-ID שלך בטלגרם
1. פתח טלגרם
2. שלח הודעה לבוט **@userinfobot**
3. הוא יחזיר לך את ה-ID המספרי שלך

### שלב 5 — הגדר את קובץ ה-.env
```bash
cp .env.example .env
```
ערוך את הקובץ `.env` ומלא את כל הפרטים.

---

## הפעלה

```bash
python bot.py
```

**בפעם הראשונה** — הבוט יבקש ממך להתחבר עם מספר הטלפון שלך (כמו Telegram Web). תצטרך להזין קוד אימות. זה קורה רק פעם אחת ונשמר ב-`trade_bot_session.session`.

---

## הפעלה רציפה (ברקע)

### על Mac/Linux:
```bash
nohup python bot.py > bot.log 2>&1 &
```

### עם screen:
```bash
screen -S tradebot
python bot.py
# Ctrl+A ואז D לצאת בלי לעצור
```

### על שרת עם systemd:
צור קובץ `/etc/systemd/system/tradebot.service`:
```ini
[Unit]
Description=Trade Signal Bot

[Service]
WorkingDirectory=/path/to/trade-bot
ExecStart=/usr/bin/python3 bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```
```bash
systemctl enable tradebot
systemctl start tradebot
```

---

## דוגמה להתראה שתקבל

```
🟢 LONG
━━━━━━━━━━━━━━━━
📌 נכס: BTC/USDT
💲 מחיר: 67,500
📝 נפתחה פוזיציית לונג על ביטקוין
━━━━━━━━━━━━━━━━
📢 מקור: @channel_name

ההודעה המקורית:
BTC LONG @ 67500 🚀 TP 70000 SL 65000
```

---

## שאלות נפוצות

**הבוט לא מזהה כראוי?**  
ערוך את `SYSTEM_PROMPT` בקובץ `bot.py` — הוסף דוגמאות של הודעות אמיתיות מהערוץ שלך.

**רוצה לעקוב אחרי כמה ערוצים?**  
שנה את `CHANNEL_USERNAME` ברשימה:
```python
CHANNELS = ["@channel1", "@channel2"]
@client.on(events.NewMessage(chats=CHANNELS))
```
