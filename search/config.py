from cleaning.config import OUT, ROOT

MODEL = "BAAI/bge-small-en-v1.5"
MODEL_DIR = ROOT / "models"
UNITS_FILE = OUT / "knowledge_units.jsonl"
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
KEYWORD_WEIGHT = 0.3
STOPWORDS = {"a", "an", "the", "is", "are", "am", "i", "my", "me", "we", "our", "you", "your", "what", "when", "how",
             "who", "which", "do", "does", "can", "must", "should", "may", "be", "to", "of", "for", "and", "or", "in",
             "on", "at", "by", "with", "it", "this", "that", "show", "tell", "about",
             "give", "please", "need", "know", "confidential", "information", "info", "details"}
MIN_SCORE = 0.78
SURE_SCORE = 0.85
