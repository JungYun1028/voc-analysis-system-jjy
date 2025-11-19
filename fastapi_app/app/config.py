import json
from functools import lru_cache
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]
SECRET_PATH = ROOT_DIR / "secret.json"


class SecretConfigError(RuntimeError):
    """secret.json 로딩 실패 시 발생하는 예외."""


@lru_cache(maxsize=1)
def load_api_key() -> str:
    if not SECRET_PATH.exists():
        raise SecretConfigError("secret.json 파일을 찾을 수 없습니다.")

    with SECRET_PATH.open("r", encoding="utf-8") as fp:
        data = json.load(fp)

    key = data.get("openai_api_key")
    if not key:
        raise SecretConfigError("secret.json 안에서 'openai_api_key'를 찾을 수 없습니다.")

    return key

