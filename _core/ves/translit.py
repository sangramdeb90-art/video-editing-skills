"""Devanagari -> readable Roman Hinglish (with schwa deletion) + English term restoration.

"ये एक्सरसाइज आपके लैट्स को हिट करती है" -> "ye exercise aapke lats ko hit karti hai"
"""
import re

V = {'अ': 'a', 'आ': 'aa', 'इ': 'i', 'ई': 'ee', 'उ': 'u', 'ऊ': 'oo', 'ऋ': 'ri', 'ए': 'e', 'ऐ': 'ai', 'ओ': 'o', 'औ': 'au',
     'ऑ': 'o', 'ऍ': 'e'}
M = {'ा': 'a', 'ि': 'i', 'ी': 'i', 'ु': 'u', 'ू': 'u', 'ृ': 'ri', 'े': 'e', 'ै': 'ai', 'ो': 'o', 'ौ': 'au', 'ॉ': 'o', 'ॅ': 'e'}
C = {'क': 'k', 'ख': 'kh', 'ग': 'g', 'घ': 'gh', 'ङ': 'n', 'च': 'ch', 'छ': 'chh', 'ज': 'j', 'झ': 'jh', 'ञ': 'n', 'ट': 't', 'ठ': 'th',
     'ड': 'd', 'ढ': 'dh', 'ण': 'n', 'त': 't', 'थ': 'th', 'द': 'd', 'ध': 'dh', 'न': 'n', 'प': 'p', 'फ': 'ph', 'ब': 'b', 'भ': 'bh',
     'म': 'm', 'य': 'y', 'र': 'r', 'ल': 'l', 'व': 'v', 'श': 'sh', 'ष': 'sh', 'स': 's', 'ह': 'h', 'क़': 'q', 'ख़': 'kh', 'ग़': 'g',
     'ज़': 'z', 'ड़': 'd', 'ढ़': 'rh', 'फ़': 'f', 'य़': 'y'}
NUKTA, VIRAMA, ANUSVARA, CHANDRA, VISARGA = '़', '्', 'ं', 'ँ', 'ः'
DIGITS = str.maketrans('०१२३४५६७८९', '0123456789')

# Common words people expect spelled a certain way in Hinglish captions
WORDS = {'है': 'hai', 'हैं': 'hain', 'में': 'mein', 'नहीं': 'nahi', 'क्या': 'kya', 'क्यों': 'kyun', 'यह': 'yeh', 'ये': 'ye',
         'वह': 'woh', 'वो': 'wo', 'और': 'aur', 'कि': 'ki', 'की': 'ki', 'के': 'ke', 'का': 'ka', 'को': 'ko', 'से': 'se', 'पर': 'par',
         'भी': 'bhi', 'तो': 'toh', 'हम': 'hum', 'तुम': 'tum', 'आप': 'aap', 'मैं': 'main', 'एक': 'ek', 'दो': 'do', 'तीन': 'teen',
         'चार': 'chaar', 'पांच': 'paanch', 'पाँच': 'paanch', 'करो': 'karo', 'करें': 'karein', 'होता': 'hota', 'होती': 'hoti',
         'बहुत': 'bahut', 'ज़्यादा': 'zyada', 'ज्यादा': 'zyada', 'कम': 'kam', 'अपने': 'apne', 'अपना': 'apna', 'सही': 'sahi',
         'गलत': 'galat', 'ग़लत': 'galat', 'अब': 'ab', 'जब': 'jab', 'सब': 'sab', 'कुछ': 'kuch', 'हाँ': 'haan', 'हां': 'haan'}

# English words people say in Hinglish, as whisper often writes them in Devanagari
ENGLISH = {'प्रोटीन': 'protein', 'वर्कआउट': 'workout', 'जिम': 'gym', 'कार्ब्स': 'carbs', 'कार्ब': 'carb', 'फैट': 'fat',
           'मसल': 'muscle', 'मसल्स': 'muscles', 'एक्सरसाइज': 'exercise', 'एक्सरसाइज़': 'exercise', 'सेट': 'set', 'सेट्स': 'sets',
           'रेप': 'rep', 'रेप्स': 'reps', 'डाइट': 'diet', 'कैलोरी': 'calorie', 'कैलोरीज': 'calories', 'वेट': 'weight',
           'लॉस': 'loss', 'गेन': 'gain', 'फॉर्म': 'form', 'बैक': 'back', 'चेस्ट': 'chest', 'शोल्डर': 'shoulder', 'लेग्स': 'legs',
           'लैट्स': 'lats', 'बाइसेप्स': 'biceps', 'ट्राइसेप्स': 'triceps', 'स्क्वाट': 'squat', 'डेडलिफ्ट': 'deadlift',
           'बेंच': 'bench', 'प्रेस': 'press', 'रो': 'row', 'ग्रिप': 'grip', 'स्ट्रेच': 'stretch', 'कार्डियो': 'cardio',
           'सप्लीमेंट': 'supplement', 'क्रिएटिन': 'creatine', 'व्हे': 'whey', 'हिट': 'hit', 'टारगेट': 'target',
           'कार': 'car', 'बैटरी': 'battery', 'इंजन': 'engine', 'माइलेज': 'mileage', 'पावर': 'power', 'टॉर्क': 'torque',
           'स्पीड': 'speed', 'रेंज': 'range', 'चार्जिंग': 'charging', 'फीचर': 'feature', 'फीचर्स': 'features',
           'वीडियो': 'video', 'चैनल': 'channel', 'सब्सक्राइब': 'subscribe', 'लाइक': 'like', 'कमेंट': 'comment',
           'शेयर': 'share', 'रील': 'reel', 'टिप': 'tip', 'टिप्स': 'tips', 'हैक': 'hack', 'प्रॉब्लम': 'problem',
           'सॉल्यूशन': 'solution', 'रिजल्ट': 'result', 'रिजल्ट्स': 'results', 'बेसिकली': 'basically',
           'एक्चुअली': 'actually', 'ओके': 'ok', 'स्टेप': 'step', 'टाइम': 'time', 'डे': 'day', 'वीक': 'week',
           'मंथ': 'month', 'ईयर': 'year', 'परसेंट': 'percent', 'किलो': 'kilo', 'ग्राम': 'gram', 'मीटर': 'meter'}


def _syllables(word):
    """Split into units of (consonant cluster, vowel sign or inherent a)."""
    out, i, n = [], 0, len(word)
    while i < n:
        ch = word[i]
        if ch in V:
            out.append(('', V[ch], False)); i += 1
        elif ch in C or (i + 1 < n and word[i + 1] == NUKTA):
            cons = C.get(ch + NUKTA, C.get(ch, '')) if (i + 1 < n and word[i + 1] == NUKTA) else C.get(ch, '')
            i += 2 if (i + 1 < n and word[i + 1] == NUKTA) else 1
            if i < n and word[i] == VIRAMA:
                out.append((cons, '', False)); i += 1
            elif i < n and word[i] in M:
                out.append((cons, M[word[i]], False)); i += 1
            else:
                out.append((cons, 'a', True))
        elif ch in (ANUSVARA, CHANDRA):
            out.append(('', 'n', False)); i += 1
        elif ch == VISARGA:
            out.append(('', 'h', False)); i += 1
        else:
            out.append(('', ch, False)); i += 1
    return out


def roman_word(w):
    if w in ENGLISH:
        return ENGLISH[w]
    if w in WORDS:
        return WORDS[w]
    if not re.search(r'[ऀ-ॿ]', w):
        return w
    core = re.sub(r'[^ऀ-ॿ]', '', w)
    pre, post = w.split(core, 1) if core and core in w else ('', '')
    sy = _syllables(core)
    # schwa deletion: drop the inherent 'a' word-finally, and in C a C V patterns in the middle (kar-ta -> karta)
    vals = [list(s) for s in sy]
    if vals and vals[-1][2] and len(vals) > 1:
        vals[-1][1] = ''
    k = len(vals) - 2
    while k >= 1:  # medial schwa: V C(a) C V -> drop the a (kar-a-ti -> karti), never two in a row
        if vals[k][2] and vals[k][1] == 'a' and vals[k + 1][0] and vals[k + 1][1] and vals[k - 1][1]:
            vals[k][1] = ''
            k -= 2
        else:
            k -= 1
    s = ''.join(c + v for c, v, _ in vals)
    s = s.replace('aa', 'aa').translate(DIGITS)
    return pre + s + post


def to_hinglish(text):
    return ' '.join(roman_word(w) for w in str(text).split(' ')).translate(DIGITS).replace('।', '.')


def english_terms_to_latin(text):
    """Keep Devanagari, but restore English words to English (for native-script captions)."""
    return ' '.join(ENGLISH.get(re.sub(r'[^ऀ-ॿ]', '', w), w) if re.sub(r'[^ऀ-ॿ]', '', w) in ENGLISH else w
                    for w in str(text).split(' ')).replace('।', '.')
