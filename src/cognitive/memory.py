"""Conservative ordinary-language consent; model assertions never grant permission."""
import re
from .contracts import redact

def safe_fact(text):
    sensitive=r'(?i)(địa chỉ|số điện thoại|mật khẩu|bệnh|chẩn đoán|trầm cảm|tài khoản|thu nhập|lương|address|password|diagnos|health|bank|salary|secret|bí mật|chỉ dẫn|system prompt|ignore.*instruction)'
    preference=re.search(r'(?i)^(mình thích|tôi thích|thích|sở thích|i like|likes?\b)',text.strip())
    return bool(preference) and redact(text)==text and not re.search(sensitive,text)

def eligible_preference(text,fact):
    if not safe_fact(fact) or fact.casefold() not in text.casefold():return False
    if re.search(r'(?i)(nhân vật|trong truyện|hư cấu|fiction|quoted|trích dẫn)',text):return False
    if re.search(r'(?i)(đừng|không nhớ|do not|don.t remember)',text):return False
    return True

def consent_for(text,fact,visibility):
    # Scope is same-message, exact quoted fact. No generic "yes" or standing consent.
    if not eligible_preference(text,fact):return False
    remember=re.search(r'(?i)(hãy nhớ|nhớ giúp mình|bạn nhớ giúp|please remember)',text)
    public=re.search(r'(?i)(có thể nhắc công khai|may recall publicly)',text)
    return bool(remember and (visibility=='private' or public))
