#!/bin/bash

echo "🚀 STARTING CLEAN SAAS SYSTEM..."

PORT=8000

# =========================
# 1. KILL EVERYTHING
# =========================
echo "🧹 Killing old processes..."

pkill -f uvicorn
pkill -f ngrok
pkill -f bot.py

sleep 2

# =========================
# 2. FREE PORT
# =========================
echo "🔍 Freeing port $PORT..."

PID=$(lsof -ti :$PORT)

if [ ! -z "$PID" ]; then
  echo "⚠️ Killing process on port $PORT -> $PID"
  kill -9 $PID
fi

sleep 1

# =========================
# 3. START BACKEND
# =========================
echo "⚙️ Starting backend..."

cd backend
uvicorn main:app --host 127.0.0.1 --port $PORT --reload > ../backend.log 2>&1 &
cd ..

sleep 4

# =========================
# 4. START NGROK
# =========================
echo "🌐 Starting ngrok..."

ngrok http $PORT > ngrok.log 2>&1 &
sleep 5

# =========================
# 5. GET PUBLIC URL
# =========================
echo "🔗 Getting ngrok URL..."

NGROK_URL=$(curl -s http://127.0.0.1:4040/api/tunnels \
| grep -o '"public_url":"https:[^"]*' \
| head -n 1 \
| cut -d'"' -f4)

echo "🌍 PUBLIC URL: $NGROK_URL"

# =========================
# 6. SAVE CONFIG
# =========================
echo "💾 Writing config.py..."

cat > config.py <<EOF
API_URL = "$NGROK_URL"
WEBAPP_URL = "$NGROK_URL/ide"
EOF

# =========================
# 7. START BOT
# =========================
echo "🤖 Starting bot..."

python3 bot.py > bot.log 2>&1 &

# =========================
# DONE
# =========================
echo "=================================="
echo "✅ SYSTEM READY"
echo "=================================="
echo "Backend: http://127.0.0.1:$PORT"
echo "NGROK:   $NGROK_URL"
echo "=================================="
