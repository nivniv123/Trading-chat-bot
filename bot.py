"""
Trade Signal Bot
מאזין לערוץ טלגרם, מזהה טריידים עם Claude AI, ושולח התראות
"""
 
import os
import json
import asyncio
import logging
from anthropic import Anthropic
from telethon import TelegramClient, events
from telethon.sessions import StringSession
 
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)
log = logging.getLogger(__name__)
 
from dotenv import load_dotenv
load_dotenv()
 
TELEGRAM_API_ID     = int(os.environ["TELEGRAM_API_ID"])
TELEGRAM_API_HASH   = os.environ["TELEGRAM_API_HASH"]
ANTHROPIC_API_KEY   = os.environ["ANTHROPIC_API_KEY"]
MY_TELEGRAM_USER_ID = int(os.environ["MY_TELEGRAM_USER_ID"])
CHANNEL_USERNAME    = os.environ["CHANNEL_USERNAME"]
TELEGRAM_PHONE      = os.environ["TELEGRAM_PHONE"]
TELEGRAM_CODE       = os.environ.get("TELEGRAM_CODE", "")
SESSION_STRING      = os.environ.get("SESSION_STRING", "")
 
claude = Anthropic(api_key=ANTHROPIC_API_KEY)
 
SYSTEM_PROMPT = """אתה מנתח הודעות מקבוצת טריידינג.
המשימה שלך: לזהות אם הודעה מכילה אחת מהפעולות הבאות:
1. LONG - פתיחת פוזיציית לונג (קנייה)
2. SHORT - פתיחת פוזיציית שורט (מכירה בחסר)
3. CLOSE - סגירת פוזיציה (יציאה מטרייד)
4. TAKE_PROFIT - לקיחת רווחים (TP)
5. STOP_LOSS - הגעה לסטופ לוס (SL)
 
אם ההודעה לא מכילה אף אחת מהפעולות האלה — החזר NOT_RELEVANT.
 
החזר תמיד JSON בלבד, ללא טקסט נוסף, בפורמט הזה:
{
  "action": "LONG" | "SHORT" | "CLOSE" | "TAKE_PROFIT" | "STOP_LOSS" | "NOT_RELEVANT",
  "asset": "שם הנכס אם מוזכר, אחרת null",
  "price": "מחיר אם מוזכר, אחרת null",
  "details": "תיאור קצר של מה שקרה בשפה שבה ההודעה נכתבה"
}"""
 
 
def analyze_message(text: str) -> dict | None:
    try:
        response = claude.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=300,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": f"הודעה לניתוח:\n{text}"}]
        )
        raw = response.content[0].text.strip()
        raw = raw.replace("```json", "").replace("```", "").strip()
        return json.loads(raw)
    except Exception as e:
        log.error(f"שגיאה בניתוח Claude: {e}")
        return None
 
 
def format_alert(analysis: dict, original_text: str, channel: str) -> str:
    action  = analysis.get("action", "")
    asset   = analysis.get("asset") or "לא צוין"
    price   = analysis.get("price") or "לא צוין"
    details = analysis.get("details", "")
 
    emoji_map = {
        "LONG":        "🟢 LONG",
        "SHORT":       "🔴 SHORT",
        "CLOSE":       "⬜ סגירת פוזיציה",
        "TAKE_PROFIT": "💰 לקיחת רווחים (TP)",
        "STOP_LOSS":   "🛑 סטופ לוס (SL)",
    }
    label = emoji_map.get(action, action)
 
    return (
        f"{label}\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"📌 נכס: {asset}\n"
        f"💲 מחיר: {price}\n"
        f"📝 {details}\n"
        f"━━━━━━━━━━━━━━━━\n"
        f"📢 מקור: {channel}\n\n"
        f"ההודעה המקורית:\n{original_text[:300]}"
    )
 
 
async def main():
    # אם יש SESSION_STRING — השתמש בו (לא צריך אימות שוב)
    if SESSION_STRING:
        session = StringSession(SESSION_STRING)
        log.info("🔑 משתמש ב-Session קיים")
    else:
        session = StringSession()
 
    client = TelegramClient(session, TELEGRAM_API_ID, TELEGRAM_API_HASH)
 
    if SESSION_STRING:
        await client.connect()
        if not await client.is_user_authorized():
            log.error("❌ Session לא תקין, צריך לייצר אחד חדש")
            return
    else:
        # אימות ראשוני — שולח קוד
        await client.connect()
        if not await client.is_user_authorized():
            log.info(f"📱 שולח קוד לטלפון {TELEGRAM_PHONE}...")
            await client.send_code_request(TELEGRAM_PHONE)
 
            if not TELEGRAM_CODE:
                log.error("❌ הוסף את TELEGRAM_CODE למשתני הסביבה!")
                log.info("📲 בדוק את הטלגרם שלך — קיבלת קוד. הוסף אותו כמשתנה TELEGRAM_CODE ועשה Deploy מחדש")
                return
 
            await client.sign_in(TELEGRAM_PHONE, TELEGRAM_CODE)
            session_string = client.session.save()
            log.info(f"✅ מחובר! שמור את ה-SESSION_STRING הזה:\n{session_string}")
            log.info("הוסף אותו כמשתנה SESSION_STRING ב-Render ועשה Deploy מחדש")
            return
 
    log.info("✅ מחובר לטלגרם!")
 
    channel_entity = await client.get_entity(int(CHANNEL_USERNAME) if CHANNEL_USERNAME.lstrip('-').isdigit() else CHANNEL_USERNAME)
    log.info(f"✅ מאזין לערוץ: {channel_entity.title}")
 
    @client.on(events.NewMessage(chats=channel_entity))
    async def handler(event):
        text = event.message.text
        if not text or len(text.strip()) < 5:
            return
 
        log.info(f"📨 הודעה חדשה: {text[:80]}...")
        analysis = analyze_message(text)
        if not analysis:
            return
 
        action = analysis.get("action")
        log.info(f"🔍 זוהה: {action}")
 
        if action == "NOT_RELEVANT":
            return
 
        alert = format_alert(analysis, text, CHANNEL_USERNAME)
        await client.send_message(MY_TELEGRAM_USER_ID, alert)
        log.info(f"✅ התראה נשלחה: {action}")
 
    log.info("🤖 הבוט פעיל — ממתין להודעות...")
    await client.run_until_disconnected()
 
 
if __name__ == "__main__":
    asyncio.run(main())
