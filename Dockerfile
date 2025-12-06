FROM python:3.13
WORKDIR /app

# 必要なパッケージのインストール
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# ライブラリのインストール
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ソースコードのコピー
COPY src/ ./src/

# Streamlitのポートを開放
EXPOSE 8501

# 起動コマンド
CMD ["streamlit", "run", "src/app.py", "--server.address=0.0.0.0"]