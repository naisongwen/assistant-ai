import pypinyin

def convert_to_pinyin(text):
    pinyin_text = ""
    for char in text:
        if char in pypinyin.punctuation_list:
            pinyin_text += char
        else:
            pinyin = pypinyin.lazy_pinyin(char)
            pinyin_text += "".join(pinyin)
    return pinyin_text

text = "你好，世界！"
pinyin_text = convert_to_pinyin(text)
print(pinyin_text)