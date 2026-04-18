import xml.etree.ElementTree as ET

# 从字符串解析 SSML
ssml_string = '''
<speaker>
<p>怎么不打字了，继续又要继续，可以，你这种要求肯定得满足一下啊。这个河蟹也是你能染指的？
干嘛我的战利品呢？我的战利品被窃去了。又要继续。</p><break time="0.01"/><p>这还满足不了他吗？
等着看你的技能，就等你打残了。
他想卡视野，然后来抢，我知道他要来抢，直接给他惩。</p></speaker>
'''

ssml_list=[]
source = '''怎么不打字了，继续又要继续，可以，你这种要求肯定得满足一下啊。这个河蟹也是你能染指的？干嘛我的战利品呢？我的战利品被窃去了。又要继续。|这还满足不了他吗？等着看你的技能，就等你打残了。他想卡视野，然后来抢，我知道他要来抢，直接给他惩。'''
ss=source.split('|')
for s in ss:
    ssml_list.append('<p>'+s+'</p>')
ssml_string='<break time="0.01"/>'.join(ssml_list)
ssml_string='<speaker>'+ssml_string +'</speaker>'
print(ssml_string)
# 解析 SSML
root = ET.fromstring(ssml_string)

# 遍历 SSML 标记并提取内容
#ter_elements=root.iter()
iter_elements = list(root.iter())
print(len(list(iter_elements)))
index=0
for element in iter_elements:
    print(element)
    print(element.tag, element.attrib)
    if element.tag=='break':
        print(element.attrib.get('time'))
    print(element.text)
    print('\n')
