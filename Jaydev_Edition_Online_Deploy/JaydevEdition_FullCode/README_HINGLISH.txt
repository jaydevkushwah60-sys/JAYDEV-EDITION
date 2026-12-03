JAYDEV EDITION - ONLINE DEPLOYMENT PACKAGE

IS BUILD ME KYA WORK KARTA HAI
- Video upload (500 MB app-side limit)
- FFmpeg se evenly-spaced MP4 candidate clips
- 10 / 15 / 20 clip options (source duration allow kare to)
- 9:16, 16:9, 1:1 output
- 15-90 sec recommended duration settings
- React frontend + FastAPI backend same website se serve hote hain
- Dockerfile aur Hugging Face Spaces config included

KYA ABHI IMPLEMENT NAHI HAI
AI best-moment detection/ranking, YouTube link processing, Whisper captions,
character tracking, face swap, trends, hooks, titles/hashtags aur advanced
AI editing abhi is package mein implemented nahi hain. Current clips evenly
spaced candidates hain; AI-selected highlights nahi.

ONLINE DEPLOY (HUGGING FACE SPACES)
1. https://huggingface.co/spaces par account sign in karo.
2. Create new Space par click karo.
3. SDK = Docker select karo.
4. Visibility = Private select karo, agar account par option available ho.
5. Is package ki saari files Space ke Git repository mein upload/push karo.
6. Docker build finish hone ka wait karo; Space URL browser mein kholo.
7. Health test: apne Space URL ke end mein /api/health add karo.
   ffmpeg aur ffprobe dono true dikhne chahiye.

LOCAL FRONTEND
cd frontend
npm install
npm run dev

LOCAL BACKEND (Python 3.12 recommended; FFmpeg required)
cd backend
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000

IMPORTANT
- Free CPU hosting slow ho sakti hai aur idle hone par sleep kar sakti hai.
- Container storage persistent nahi maana ja sakta; clips turant download karo.
- Private Space access ko test karo; ye app-level login nahi banata.
- 500 MB upload limit hai, lekin free host har file process karne ki guarantee nahi deta.
- Is build ko full AI Jaydev Edition mat samajhna; listed missing AI features baad mein integrate karne honge.
