"""Conservative ordinary-language consent; model assertions never grant permission."""
import re
import unicodedata
from .contracts import redact

def safe_fact(text):
    sensitive=r'(?i)(địa chỉ|số điện thoại|mật khẩu|bệnh|chẩn đoán|trầm cảm|tài khoản|thu nhập|lương|address|password|diagnos|health|bank|salary|secret|bí mật|chỉ dẫn|system prompt|ignore.*instruction)'
    preference=re.search(r'(?i)^(mình thích|tôi thích|thích|sở thích|i like|likes?)\b\s+\S',text.strip())
    return bool(preference) and redact(text)==text and not re.search(sensitive,text)

def eligible_preference(text,fact):
    if not safe_fact(fact) or fact.casefold() not in text.casefold():return False
    if re.search(r'(?i)(nhân vật|trong truyện|hư cấu|fiction|quoted|trích dẫn)',text):return False
    if re.search(r'(?i)(đừng|không (?:cần )?(?:nhớ|lưu)|do not|don.t remember)',text):return False
    return True

def consent_for(text,fact,visibility):
    # Scope is same-message, exact quoted fact. No generic "yes" or standing consent.
    if not eligible_preference(text,fact):return False
    match=re.fullmatch(
        r'(?:hãy nhớ(?: giúp mình)?|nhớ giúp mình|bạn nhớ giúp(?: mình)?|please remember)'
        r'(?:\s*:\s*|\s+)(?P<claim>[^\r\n]+?)'
        r'(?:[.;]\s*(?P<public>có thể nhắc công khai|may recall publicly)[.!]?)?',
        text.strip(),re.IGNORECASE,
    )
    return bool(match and match['claim'].rstrip('.!? ').casefold()==fact.rstrip('.!? ').casefold()
                and (visibility=='private' or match['public']))


STOP_WORDS=frozenset((
    'mình tôi thích bạn cậu anh chị em nguyện nguyệt người cái đó này là có được một đã và của với '
    'nói gì sao nhé nhỉ nha không nhớ lại hôm trước lúc chuyện nói kể từng bữa chủ đề ổn nay ngày'
).split())
CALLBACK=re.compile(r'\b(chuyện đó|chủ đề đó|món đó|từ đó|cái đó|bộ đó|lúc nãy|hồi nãy|lần trước|hôm trước)\b')


def meaningful_words(text):
    return frozenset(re.findall(r'\w+',unicodedata.normalize('NFC',text.casefold()))) - STOP_WORDS


def folded_words(words):
    return {''.join(c for c in unicodedata.normalize('NFD',word) if not unicodedata.combining(c))
            .replace('đ','d') for word in words}


def grounded_relevance(fact,query,previous):
    """Use direct anchors first; consult one eligible earlier viewer turn for an explicit callback."""
    terms=meaningful_words(fact)
    anchors=meaningful_words(query)
    exact=terms & anchors
    if len(exact)>=2 or exact and exact==terms:
        return 3,len(exact)
    # Vietnamese accent folding can collide. Require two matching meaningful units.
    folded=folded_words(terms) & folded_words(anchors)
    if len(folded)>=2:
        return 2,len(folded)
    if previous and CALLBACK.search(unicodedata.normalize('NFC',query.casefold())):
        old=terms & meaningful_words(previous)
        if len(old)>=2 or old and old==terms:
            return 1,len(old)
    return 0,0
