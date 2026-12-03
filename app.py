from flask import Flask, jsonify
import os

app = Flask(__name__)

VERSION = os.getenv("APP_VERSION", "v1")


@app.route("/")
def home():
    return jsonify(message="Hello from my DevOps pipeline!", version=VERSION)


@app.route("/health")
def health():
    return jsonify(status="ok")


@app.route("/add/<int:a>/<int:b>")
def add(a, b):
    return jsonify(result=a + b)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
