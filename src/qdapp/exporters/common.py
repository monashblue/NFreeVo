DANGEROUS_PREFIXES = ("=", "+", "-", "@")

def safe_excel_text(value):
    """Force literal text, never a spreadsheet formula."""
    return "" if value is None else str(value)

def ensure_extension(path, extension):
    return path if path.lower().endswith(extension.lower()) else path + extension

def split_excel_text(text, limit=32767):
    if not text:
        return [""]
    return [text[i:i+limit] for i in range(0,len(text),limit)]
