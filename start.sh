#!/bin/bash

echo "🚀 STARTING SAAS..."

pkill -f uvicorn
pkill -f ngrok
pkill -f bot.py

cd backend
uvicorn main:app --host 127.0.0.1 --port 8000 &

sleep 2

ngrok http 8000 &

sleep 3

echo "👉 COPY NGROK URL AND PUT IN bot.py"

python3 ../bot.py