@echo off
cd /d %~dp0
echo Starting Streamlit on LAN...
echo Other devices on the same Wi-Fi can visit: http://YOUR_COMPUTER_IP:8501
python -m streamlit run app.py --server.address 0.0.0.0 --server.port 8501
pause
