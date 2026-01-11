import re

# Cyrillic to Latin mapping
CYRILLIC_TO_LATIN = {
    'а':'a','б':'b','в':'v','г':'h','ґ':'g','д':'d','е':'e','ё':'yo','є':'ye','ж':'zh','з':'z','и':'i','і':'i','ї':'yi','й':'y',
    'к':'k','л':'l','м':'m','н':'n','о':'o','п':'p','р':'r','с':'s','т':'t','у':'u','ф':'f','х':'kh','ц':'ts','ч':'ch','ш':'sh','щ':'shch',
    'ы':'y','ь':'','ъ':'','э':'e','ю':'yu','я':'ya',
    'А':'A','Б':'B','В':'V','Г':'H','Ґ':'G','Д':'D','Е':'E','Ё':'Yo','Є':'Ye','Ж':'Zh','З':'Z','И':'I','І':'I','Ї':'Yi','Й':'Y',
    'К':'K','Л':'L','М':'M','Н':'N','О':'O','П':'P','Р':'R','С':'S','Т':'T','У':'U','Ф':'F','Х':'Kh','Ц':'Ts','Ч':'Ch','Ш':'Sh','Щ':'Shch',
    'Ы':'Y','Ь':'','Ъ':'','Э':'E','Ю':'Yu','Я':'Ya'
}

def translit(text: str) -> str:
    if not text:
        return ""
    return ''.join(CYRILLIC_TO_LATIN.get(ch, ch) for ch in text)

def slugify(text: str) -> str:
    if not text:
        return ""
    
    s = text.strip().lower()
    s = translit(s)
    s = s.replace('/', ' ')
    s = re.sub(r"[^a-z0-9\s-]", '', s)
    s = re.sub(r"\s+", '-', s)
    s = re.sub(r"-+", '-', s).strip('-')
    return s
