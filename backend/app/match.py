"""Title similarity. Uses Sentence Transformers if installed and loadable,
otherwise falls back to token containment so tests run offline."""
import re

_model = None
_tried = False


def _get_model():
    global _model, _tried
    if not _tried:
        _tried = True
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception:
            _model = None
    return _model


def _tokens(s: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", s.lower()))


# Words that change what the job IS (unlike module names such as FICO or MM).
ROLE_WORDS = {"security", "basis", "administrator", "admin", "developer", "architect",
              "manager", "analyst", "engineer", "intern", "director", "trainer", "support"}


def _penalty(claimed: str, found: str) -> float:
    """0.6 for each role-changing word in the found title that the claim lacks."""
    extra = (_tokens(found) - _tokens(claimed)) & ROLE_WORDS
    return 0.6 ** len(extra)


def token_similarity(claimed: str, found: str) -> float:
    """Share of the claimed role's words in the found title, minus role-word penalty."""
    a, b = _tokens(claimed), _tokens(found)
    return (len(a & b) / len(a)) * _penalty(claimed, found) if a else 0.0


def similarity(claimed: str, found: str | None) -> float:
    if not found:
        return 0.0
    model = _get_model()
    if model is None:
        return token_similarity(claimed, found)
    from sentence_transformers import util
    emb = model.encode([claimed, found], convert_to_tensor=True)
    return float(util.cos_sim(emb[0], emb[1])) * _penalty(claimed, found)
