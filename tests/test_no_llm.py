"""Hard rule 1: no LLM, embedding model, OCR model or AI API anywhere under src/rf_catalog/."""
import ast
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parents[1] / "src" / "rf_catalog"

BANNED_MODULES = {
    "openai", "anthropic", "google", "genai", "vertexai", "transformers", "torch", "tensorflow",
    "sentence_transformers", "langchain", "langchain_core", "llama_index", "llama_cpp", "ollama",
    "cohere", "mistralai", "litellm", "huggingface_hub", "pytesseract", "easyocr", "paddleocr",
}
# The pipeline reads local files only, so it has no reason to make any network call.
NETWORK_MODULES = {"requests", "httpx", "httpx2", "urllib", "aiohttp", "socket", "http"}
BANNED_TEXT = [
    "api.openai.com", "api.anthropic.com", "generativelanguage.googleapis.com", "api.cohere",
    "api.mistral.ai", "huggingface.co", "openrouter.ai",
]


def _source_files() -> list[Path]:
    files = sorted(PACKAGE_DIR.rglob("*.py"))
    assert files, "no source files found under src/rf_catalog"
    return files


def _imported_roots(path: Path) -> set[str]:
    roots = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            roots.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            roots.add(node.module.split(".")[0])
    return roots


def test_no_ai_library_is_imported():
    for path in _source_files():
        banned = _imported_roots(path) & BANNED_MODULES
        assert not banned, f"{path.name} imports {sorted(banned)}"


def test_no_network_library_is_imported():
    for path in _source_files():
        banned = _imported_roots(path) & NETWORK_MODULES
        assert not banned, f"{path.name} imports {sorted(banned)}"


def test_no_ai_api_host_in_source():
    for path in _source_files():
        text = path.read_text(encoding="utf-8").lower()
        for needle in BANNED_TEXT:
            assert needle not in text, f"{path.name} mentions {needle}"


def test_requirements_have_no_ai_library():
    requirements = (PACKAGE_DIR.parents[1] / "requirements.txt").read_text(encoding="utf-8").lower()
    for name in ["openai", "anthropic", "google-genai", "transformers", "torch", "langchain"]:
        assert f"\n{name}==" not in "\n" + requirements, f"requirements.txt lists {name}"
