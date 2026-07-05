from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import dotenv_values
import yaml
import os

app = FastAPI()

# Allow CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Defaults
# -----------------------------
config = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000"
}

# -----------------------------
# YAML
# -----------------------------
with open("config.development.yaml", "r") as f:
    yaml_config = yaml.safe_load(f)

config.update(yaml_config)

# -----------------------------
# .env
# -----------------------------
env_file = dotenv_values(".env")

if "APP_PORT" in env_file:
    config["port"] = int(env_file["APP_PORT"])

if "NUM_WORKERS" in env_file:
    config["workers"] = int(env_file["NUM_WORKERS"])

if "APP_API_KEY" in env_file:
    config["api_key"] = env_file["APP_API_KEY"]

# -----------------------------
# OS Environment Variables
# -----------------------------
if os.getenv("APP_PORT"):
    config["port"] = int(os.getenv("APP_PORT"))

if os.getenv("APP_WORKERS"):
    config["workers"] = int(os.getenv("APP_WORKERS"))

if os.getenv("APP_DEBUG"):
    config["debug"] = os.getenv("APP_DEBUG").lower() in (
        "true",
        "1",
        "yes",
        "on",
    )

if os.getenv("APP_LOG_LEVEL"):
    config["log_level"] = os.getenv("APP_LOG_LEVEL")

if os.getenv("APP_API_KEY"):
    config["api_key"] = os.getenv("APP_API_KEY")


@app.get("/effective-config")
def effective_config(set: list[str] = Query(default=[])):
    final_config = config.copy()

    # CLI overrides
    for item in set:
        key, value = item.split("=", 1)

        if key in ("port", "workers"):
            final_config[key] = int(value)

        elif key == "debug":
            final_config[key] = value.lower() in (
                "true",
                "1",
                "yes",
                "on",
            )

        else:
            final_config[key] = value

    # Mask API key
    final_config["api_key"] = "****"

    return final_config