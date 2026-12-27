# SigmaMind Telegram Auto-Poster (`@sigmamindlab`)

Posts a daily **GATE / UGC-NET Psychology & Cognitive Neuroscience quiz poll** + a short link to `https://sigmamind.vercel.app/` every day at **9:00 AM IST** for free using GitHub Actions.

## 3-Minute Setup
1. Open Telegram, message **`@BotFather`**, send `/newbot`, and copy the **Bot Token**.
2. Open your channel **`@sigmamindlab`** → **Administrators → Add Administrator** → add your new bot with **Post Messages** permission.
3. Push this folder (`A:\money\telegram-bot`) to a new GitHub repo (private or public).
4. In that GitHub repo: **Settings → Secrets and variables → Actions → New repository secret**:
   - Name: `TELEGRAM_BOT_TOKEN`
   - Value: *(paste the token from BotFather)*
5. Go to the **Actions** tab → **Daily SigmaMind Telegram Quiz** → **Run workflow** to test it right away!

## Test Locally (Optional)
```powershell
$env:TELEGRAM_BOT_TOKEN="YOUR_BOT_TOKEN"
python bot_post.py
```
