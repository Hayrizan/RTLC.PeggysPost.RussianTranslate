"""Read-only extraction of selected game sprites and their atlas identifiers."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import UnityPy
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

IDS = {'resources.assets': [274,298,302,304,323,326,328,335,338,347,393,414,419,439,441,447,460,480,489,495,513,536,583,587,592,609,616,624,625,643,651,714,730,733,739],
       'sharedassets0.assets':[126,127], 'sharedassets1.assets':[7],
       'sharedassets3.assets':[3,4], 'sharedassets4.assets':[28,41,50,57,62,97,102,129,140,144,146,150,159,165,169,175,191,206,207,217],
       'sharedassets5.assets':[6,10,31,32,34], 'sharedassets7.assets':[2], 'sharedassets8.assets':[2]}

# Additional genuine raster lettering found by inspecting all 752 sprites.
EXTRA_IDS = {'resources.assets':[293,300,329,392,394,402,428,429,433,497,499,533,579,585,596,606,618,628,672,677,711],
             'sharedassets1.assets':[30,35], 'sharedassets4.assets':[81,204]}
for _file, _ids in EXTRA_IDS.items():
    IDS.setdefault(_file, []).extend(_ids)

# Hand-drawn 3x5 pixel Cyrillic alphabet, for 6–7px original labels.
PIX = dict(zip('АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ:.- ',
    ('010 101 111 101 101','111 100 110 101 110','110 101 110 101 110','111 100 100 100 100',
     '010 010 101 111 101','111 100 110 100 111','101 111 110 100 111','101 111 010 111 101',
     '110 001 010 001 110','101 101 111 101 101','010 101 111 101 101','101 101 110 101 101',
     '011 101 101 101 101','101 111 111 101 101','101 101 111 101 101','010 101 101 101 010',
     '111 101 101 101 101','110 101 110 100 100','011 100 100 100 011','111 010 010 010 010',
     '101 101 011 001 110','010 111 111 010 010','101 101 010 101 101','101 101 101 111 001',
     '101 101 111 001 001','101 101 101 101 111','101 101 101 111 001','110 010 011 010 011',
     '101 101 111 101 101','100 100 110 101 110','110 001 011 001 110','101 111 111 111 101',
     '011 101 011 101 101','000 010 000 010 000','000 000 000 000 010','000 000 111 000 000','000 000 000 000 000')))

PIX.update({'Д':'011 101 101 111 101','И':'1001 1011 1011 1101 1001',
            'Й':'010 101 111 110 101','Ы':'1001 1001 1101 1011 1101',
            'М':'1001 1111 1001 1001 1001','Л':'011 101 101 101 101',
            'Ш':'10101 10101 10101 10101 11111','Щ':'10101 10101 10101 11111 00001',
            'Ю':'1010 1011 1111 1011 1010','Я':'011 101 011 101 101',
            'З':'110 001 010 001 110','Э':'110 001 011 001 110',
            '!':'1 1 1 0 1','№':'10010 11010 10111 10010 10011',
            '0':'111 101 101 101 111','1':'010 110 010 010 111',
            '2':'110 001 010 100 111','3':'110 001 010 001 110',
            '4':'101 101 111 001 001','5':'111 100 110 001 110',
            '6':'011 100 110 101 010','7':'111 001 010 010 010',
            '8':'010 101 010 101 010','9':'010 101 011 001 110'})

# 5x7 pixel outlines with deliberate spacing. Strokes are scaled per letter,
# never by resampling the entire word (which can close counters and gaps).
BLOCK = dict(zip('АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ',(
    '01110 10001 10001 11111 10001 10001 10001',
    '11111 10000 10000 11110 10001 10001 11110',
    '11110 10001 10001 11110 10001 10001 11110',
    '11111 10000 10000 10000 10000 10000 10000',
    '00110 01010 01010 01010 10010 11111 10001',
    '11111 10000 10000 11110 10000 10000 11111',
    '01010 00000 11111 10000 11110 10000 11111',
    '10101 10101 01110 00100 01110 10101 10101',
    '11110 00001 00001 01110 00001 00001 11110',
    '10001 10011 10101 10101 11001 10001 10001',
    '01010 00100 10001 10011 10101 11001 10001',
    '10001 10010 10100 11000 10100 10010 10001',
    '00111 01001 01001 01001 01001 10001 10001',
    '10001 11011 10101 10101 10001 10001 10001',
    '10001 10001 10001 11111 10001 10001 10001',
    '01110 10001 10001 10001 10001 10001 01110',
    '11111 10001 10001 10001 10001 10001 10001',
    '11110 10001 10001 11110 10000 10000 10000',
    '01111 10000 10000 10000 10000 10000 01111',
    '11111 00100 00100 00100 00100 00100 00100',
    '10001 10001 10001 01111 00001 00010 11100',
    '00100 01110 10101 10101 01110 00100 00100',
    '10001 10001 01010 00100 01010 10001 10001',
    '10010 10010 10010 10010 10010 11111 00001',
    '10001 10001 10001 01111 00001 00001 00001',
    '10101 10101 10101 10101 10101 10101 11111',
    '101010 101010 101010 101010 101010 111111 000001',
    '11000 01000 01000 01110 01001 01001 01110',
    '10001 10001 10001 11101 10101 10101 11101',
    '10000 10000 10000 11110 10001 10001 11110',
    '11110 00001 00001 01111 00001 00001 11110',
    '10010 10101 10101 11101 10101 10101 10010',
    '01111 10001 10001 01111 00101 01001 10001')))
BLOCK.update({'0':'01110 10001 10011 10101 11001 10001 01110',
    '1':'00100 01100 00100 00100 00100 00100 01110',
    '2':'01110 10001 00001 00110 01000 10000 11111',
    '3':'11110 00001 00001 01110 00001 00001 11110',
    '4':'00010 00110 01010 10010 11111 00010 00010',
    '5':'11111 10000 10000 11110 00001 00001 11110',
    '6':'01110 10000 10000 11110 10001 10001 01110',
    '7':'11111 00001 00010 00100 01000 01000 01000',
    '8':'01110 10001 10001 01110 10001 10001 01110',
    '9':'01110 10001 10001 01111 00001 00001 01110',
    ' ':'000 000 000 000 000 000 000','-':'000 000 000 111 000 000 000',
    '.':'0 0 0 0 0 0 1',':':'0 0 1 0 0 1 0','!':'1 1 1 1 1 0 1',
    '№':'100100 110101 101101 100101 100110 100100 100111',
    '(':'001 010 100 100 100 010 001',')':'100 010 001 001 001 010 100',
    '$':'00100 01111 10100 01110 00101 11110 00100',
    '*':'00000 10101 01110 11111 01110 10101 00000',
    ',':'00 00 00 00 00 01 10',"'":'1 1 1 0 0 0 0'})

def block_mask(text, width, height, bold=False):
    rows=[BLOCK[c].split() for c in text]
    units=[len(g[0]) for g in rows]
    # One genuinely transparent pixel between every neighbouring glyph.
    gap=max(1, round(width/(sum(units)+len(units)-1)))
    usable=width-gap*(len(rows)-1)
    if usable < len(rows): raise ValueError(f'Cannot fit {text!r} in {width}px')
    # Round cumulative widths, so final glyph ends exactly at width.
    bounds=[round(usable*sum(units[:i])/sum(units)) for i in range(len(units)+1)]
    mask=Image.new('L',(width,height)); x=0
    for i,g in enumerate(rows):
        gw=max(1,bounds[i+1]-bounds[i]); src=Image.new('L',(units[i],7))
        for y,row in enumerate(g):
            for px,v in enumerate(row):
                if v=='1': src.putpixel((px,y),255)
        glyph=src.resize((gw,height),Image.Resampling.NEAREST)
        if bold and gw>=10 and height>=16:
            # Thicken within each glyph box; retain spaces and counters.
            glyph=glyph.filter(ImageFilter.MaxFilter(3))
        mask.paste(glyph,(x,0)); x+=gw+gap
    return mask

def tiny_mask(text, limit=None):
    glyphs = [PIX[c].split() for c in text]
    widths = [len(g[0]) for g in glyphs]
    gaps = [1]*(len(glyphs)-1)
    # Squeeze only inter-letter spacing before reducing actual glyphs.
    total=sum(widths)+sum(gaps)
    if limit is not None and total>limit:
        order=sorted(range(len(gaps)),key=lambda i:sum(a[-1]=='1' and b[0]=='1' for a,b in zip(glyphs[i],glyphs[i+1])))
        for i in order:
            if total<=limit:break
            gaps[i]=0; total-=1
    mask=Image.new('L',(max(1,total),5))
    offset=0
    for i,glyph in enumerate(glyphs):
        for y,row in enumerate(glyph):
            for x,v in enumerate(row):
                if v=='1': mask.putpixel((offset+x,y),255)
        offset+=widths[i]+(gaps[i] if i<len(gaps) else 0)
    if limit is not None and mask.width>limit:
        mask=mask.resize((limit,5),Image.Resampling.NEAREST)
    return mask

def fit(mask, width, height):
    if mask.width > width or mask.height != height:
        mask=mask.resize((min(width,mask.width),height),Image.Resampling.NEAREST)
    return mask

def stamp_mask(text, font_path, width, height):
    font=ImageFont.truetype(str(font_path),64)
    b=font.getbbox(text)
    mask=Image.new('L',(b[2]-b[0]+4,b[3]-b[1]+4))
    ImageDraw.Draw(mask).text((2-b[0],2-b[1]),text,font=font,fill=255,stroke_width=1,stroke_fill=255)
    mask=mask.point(lambda p:255 if p>=128 else 0)
    mask=mask.crop(mask.getbbox())
    return mask.resize((width,height),Image.Resampling.NEAREST)

def replacements(out):
    dest=out/'ru'; dest.mkdir(exist_ok=True)
    src=out/'originals'
    font=out.parent/'fonts'/'basis33.ttf'
    windows_fonts=Path(os.environ.get('WINDIR',r'C:\Windows'))/'Fonts'
    heavy=windows_fonts/'impact.ttf'
    serif=windows_fonts/'georgiab.ttf'
    if not heavy.is_file(): heavy=font
    if not serif.is_file(): serif=font
    def load(key): return Image.open(src/(key+'.png')).convert('RGBA')
    def save(key, im):
        assert im.size==load(key).size
        im.save(dest/(key+'.png'))
    def tiny(key, lines, ink, underline=False, shadow=None):
        orig=load(key); im=Image.new('RGBA',orig.size,(*ink,0))
        for i,line in enumerate(lines):
            mask=tiny_mask(line,im.width); mask=fit(mask,im.width,5)
            x=(im.width-mask.width)//2; y=i*6
            if shadow:
                halo=Image.new('L',im.size); halo.paste(mask,(x,y+1)); halo=halo.filter(ImageFilter.MaxFilter(3))
                im.paste((*shadow,178),(0,0,im.width,im.height),halo)
            im.paste((*ink,255),(x,y,x+mask.width,y+mask.height),mask)
        if underline: ImageDraw.Draw(im).line((0,im.height-1,im.width-1,im.height-1),fill=(*ink,255))
        save(key,im)
    tiny('resources.assets_274',['ВЫХОД'],(31,35,45))
    tiny('resources.assets_298',['ЭТА КНИГА','ПРИНАДЛЕЖИТ:'],(49,52,50))
    tiny('resources.assets_347',['УПРАВЛЕНИЕ'],(31,35,45))
    tiny('resources.assets_439',['ВЫДАНО:'],(49,52,50),True)
    tiny('resources.assets_447',['ИЗДАНО И СШИТО:'],(49,52,50),True)
    tiny('sharedassets4.assets_140',['ЗАПИСЬ...'],(227,201,101),shadow=(35,36,35))
    tiny('resources.assets_587',['ЗВУК'],(31,35,45))
    tiny('resources.assets_609',['МУЗЫКА'],(31,35,45))
    tiny('resources.assets_616',['АТМОСФЕРА'],(31,35,45))
    def stamp(key, specs, ink, face=heavy):
        im=load(key)
        for box,txt in specs:
            x,y,r,b=box
            im.paste((*ink,0),box)
            mask=block_mask(txt,r-x-2,b-y-2,bold=face==heavy)
            im.paste((*ink,255),(x+1,y+1,r-1,b-1),mask)
        save(key,im)
    stamp('sharedassets5.assets_10',[((10,7,132,36),'ПЕРЕПЛАТА')],(57,62,46))
    stamp('sharedassets5.assets_32',[((10,7,150,36),'НЕДОПЛАТА')],(124,69,69))
    stamp('sharedassets5.assets_31',[((10,8,238,40),'404 НЕ ТОТ РЕЙС')],(70,78,99))
    stamp('sharedassets5.assets_34',[((10,11,91,39),'НЕТ'),((10,40,91,69),'ПЕЧАТИ')],(47,55,70))
    stamp('sharedassets1.assets_7',[((4,5,64,14),'ЗАВЕРШЕНО')],(88,54,54))
    stamp('resources.assets_323',[((2,2,47,19),'СРОЧНО')],(47,55,70),font)
    stamp('resources.assets_624',[((3,3,60,18),'СРОЧНО')],(47,55,70))
    for sid in (338,625,714,739):
        key=f'resources.assets_{sid}'; im=load(key)
        paper=(237,230,203,255); red=(185,122,96,255); ribbon=(204,168,123,255)
        im.paste(paper,(4,42,51,50))
        mask=tiny_mask('НАБОР МАРОК',45); im.paste(red,(5,43,5+mask.width,48),mask)
        if sid!=739:
            for y in range(30,41):
                for x in range(9,46):
                    if im.getpixel((x,y))[:3]==(60,36,36): im.putpixel((x,y),ribbon)
            mask=tiny_mask('СТАРТ')
            for py in range(mask.height):
                for px in range(mask.width):
                    if mask.getpixel((px,py)):
                        im.putpixel((17+px,33+py-round((px-mask.width/2)*.20)),(60,36,36,255))
        save(key,im)
    # Title uses the original text-free lighthouse postcard artwork as its base.
    key='sharedassets0.assets_127'; im=load(key); clean=load('sharedassets3.assets_4')
    # The unlettered postcard has the same drawing with slightly different grain.
    # Keep every original pixel outside the old lettering mask.
    diff=ImageChops.difference(im.convert('RGB'),clean.convert('RGB'))
    mask=Image.new('L',im.size)
    for y in range(5,112):
        for x in range(85,297):
            if max(diff.getpixel((x,y)))>26: mask.putpixel((x,y),255)
    mask=mask.filter(ImageFilter.MaxFilter(3)); im.paste(clean,(0,0),mask)
    for txt,box in [('ПОЧТА',(97,11,286,55)),('ПЕГГИ',(137,61,286,102))]:
        x,y,r,b=box; mask=stamp_mask(txt,serif,r-x,b-y)
        for dx,dy,col in [(2,3,(54,53,52,255)),(-1,-1,(255,248,213,255)),(0,0,(237,230,203,255))]:
            im.paste(col,(x+dx,y+dy,r+dx,b+dy),mask)
    save(key,im)
    # Postcard heading: flat paper, preserve stamps, postmarks and address lines.
    for key in ('sharedassets3.assets_3','sharedassets7.assets_2','sharedassets8.assets_2'):
        im=load(key)
        # Original heading is centred at x=157, y=17 on all three variants.
        bg=im.getpixel((90,17)); ink=im.getpixel((157,9))
        # Sample the modal opaque paper and cream colours from heading region.
        from collections import Counter
        colors=Counter(im.crop((90,6,225,28)).get_flattened_data())
        bg=colors.most_common(1)[0][0]
        ink=max((c for c in colors if c[3] and c!=bg),key=lambda c:sum(c[:3]))
        im.paste(bg,(105,8,212,25))
        mask=stamp_mask('ОТКРЫТКА',font,92,13)
        im.paste(ink,(112,9,204,22),mask)
        save(key,im)

    def draw(im, box, txt, ink, face=None, height=None, align='center'):
        x,y,r,b=box; h=height or b-y
        upper=txt.upper()
        if h<=9 and all(c in PIX for c in upper):
            # Native-size 3x5 glyphs; do not resample outlines from 64px.
            mask=tiny_mask(upper,r-x)
            mask=fit(mask,r-x,min(h,7 if h>=9 else 6 if h>=7 else 5))
        elif face==heavy and all(c in BLOCK for c in upper):
            mask=block_mask(upper,r-x,h,bold=False)
        elif face:
            mask=stamp_mask(txt,face,r-x,h)
        else:
            mask=tiny_mask(txt,r-x); mask=fit(mask,r-x,h)
        px=x if align=='left' else x+(r-x-mask.width)//2
        py=y+(b-y-mask.height)//2
        im.paste(ink,(px,py,px+mask.width,py+mask.height),mask)

    def erase_matching(im, box, old_colors, replacement):
        x,y,r,b=box
        for py in range(y,b):
            for px in range(x,r):
                if im.getpixel((px,py))[:3] in old_colors:
                    im.putpixel((px,py),replacement)

    # Main game controls. All non-text pixels and button outlines remain intact.
    key='sharedassets4.assets_97'; im=load(key)
    erase_matching(im,(11,5,55,14),{(39,32,28)},(204,168,123,255))
    im.paste((39,32,28,255),(12,6,54,13),block_mask('ДАЛЕЕ',42,7))
    save(key,im)
    for sid,box in [(41,(8,3,30,8)),(175,(8,2,30,7))]:
        key=f'sharedassets4.assets_{sid}'; im=load(key)
        erase_matching(im,box,{(39,32,28),(21,23,28)},(78,67,56,255))
        draw(im,(5,box[1],33,box[3]),'СОРТ.',(39,32,28,255))
        save(key,im)

    # Region overlay: exact names from translations/ru.json. Keep leader lines.
    key='resources.assets_302'; im=load(key)
    for box,txt in [((189,0,235,9),'УРОВИЦЕ'),((45,18,110,27),'НЬЮ-СИМКО'),
                    ((113,70,180,80),'О-ВА ТЕЙТОР'),((0,125,45,134),'ВЕРБУА'),
                    ((169,123,223,132),'ГАРДОНИЯ')]:
        im.paste((0,0,0,0),box)
        x,y,r,b=box
        im.paste((35,36,35,255),(x+1,y+1,r-1,y+8),block_mask(txt,r-x-2,7))
    save(key,im)
    # City overlay consists solely of glyphs. Wider labels are fitted around
    # their original centres; E/W Zed use map abbreviations to avoid overlap.
    key='resources.assets_414'; im=Image.new('RGBA',load(key).size)
    for box,txt in [((53,3,92,11),'Тронно'),((175,0,208,7),'Яшке'),
        ((78,14,133,22),'Порт-Дебит'),((18,35,45,43),'В. Зед'),
        ((64,39,95,47),'З. Зед'),((180,40,215,47),'Эйдан'),
        ((219,58,243,65),'Ниск'),((76,86,117,94),'Люсинда'),
        ((119,92,171,101),'Порт-Сиан'),((0,101,43,108),'Сент-Леон'),
        ((204,100,243,107),'Раффало'),((94,113,133,120),'Фионтар'),
        ((164,118,208,125),'Порт-Зи'),((29,130,69,137),'Фортье')]:
        draw(im,box,txt,(35,36,35,255),height=5)
    save(key,im)

    # Book/catalog banners; preserve the ribbon silhouettes and founding date.
    dark=(35,36,35,255); cream=(202,196,172,255)
    key='resources.assets_304'; im=Image.new('RGBA',load(key).size)
    draw(im,(0,0,38,7),'ОХОТА ЗА',dark,font)
    draw(im,(0,9,38,23),'МАРКАМИ',dark,heavy)
    draw(im,(1,25,37,31),'ТОМ №',dark,heavy)
    save(key,im)
    key='resources.assets_536'; im=load(key)
    for box in [(25,5,32,10),(34,3,40,8),(43,2,49,7),(51,3,58,8),(60,5,66,10)]:
        erase_matching(im,box,{dark[:3]},cream)
    # QUEST lettering is on transparent space below the ribbon.
    im.paste((0,0,0,0),(27,13,63,28))
    draw(im,(24,3,66,9),'ОХОТА ЗА',dark,font)
    draw(im,(27,13,63,27),'МАРКАМИ',dark,heavy)
    erase_matching(im,(6,16,22,23),{dark[:3]},cream)
    draw(im,(6,16,22,23),'ОСН.',dark,font)
    save(key,im)
    key='resources.assets_643'; im=load(key)
    im.paste((0,0,0,0),(16,0,59,9)); im.paste((0,0,0,0),(18,11,57,26))
    im.paste((0,0,0,0),(0,14,14,20))
    draw(im,(16,0,59,8),'ОХОТА ЗА',(255,255,255,255),font)
    draw(im,(18,11,57,26),'МАРКАМИ',(255,255,255,255),heavy)
    draw(im,(0,14,14,20),'ОСН.',(255,255,255,255),font)
    save(key,im)

    # Round rejection stamp, retain oval border and exact paper transparency.
    key='resources.assets_480'; im=load(key)
    for box in [(10,4,30,10),(3,11,34,17),(5,19,32,25)]:
        im.paste((124,69,69,0),box)
    for box,txt in [((10,4,29,10),'НЕ'),((5,11,32,17),'ДЛЯ'),((6,19,31,25),'ПОЧТЫ')]:
        draw(im,box,txt,(124,69,69,255),font)
    save(key,im)

    # New badge: retain red tag and all decorative rules below the word.
    key='resources.assets_335'; im=load(key)
    erase_matching(im,(3,1,20,7),{(221,207,153)},(185,122,96,255))
    draw(im,(3,1,20,7),'НОВ.',(221,207,153,255))
    save(key,im)

    # Bug report notes, localized badge and headings; phone graphic retained.
    paper=(215,202,150,255); gold=(227,201,101,255)
    for sid,box1,box2,badge in [(326,(4,6,40,14),(4,15,43,23),(43,2,63,14)),
                               (583,(4,3,39,12),(4,14,41,23),(40,0,60,12))]:
        key=f'resources.assets_{sid}'; im=load(key)
        erase_matching(im,box1,{dark[:3]},paper); erase_matching(im,box2,{dark[:3]},paper)
        draw(im,box1,'СООБЩИТЬ',dark,font); draw(im,box2,'ОБ ОШИБКЕ',dark,font)
        x,y,r,b=badge
        if sid==326: y=4
        erase_matching(im,(x+2,y+1,r-1,y+7),{(221,207,153),(237,230,203)},(185,122,96,255))
        draw(im,(x+2,y+1,r-1,y+7),'НОВ.',(221,207,153,255))
        save(key,im)
    key='resources.assets_419'; im=load(key)
    im.paste(paper,(2,2,38,18)); im.paste(gold,(3,3,35,8)); im.paste(gold,(3,10,37,15))
    draw(im,(3,3,35,9),'ЗОЛОТАЯ',dark,font)
    draw(im,(3,10,37,16),'МАРКА',dark,font)
    erase_matching(im,(2,40,31,48),{dark[:3]},paper)
    erase_matching(im,(2,48,59,57),{dark[:3]},paper)
    draw(im,(2,41,58,48),'ТОЧНАЯ ОПЛАТА',dark,font)
    draw(im,(2,49,58,57),'ВСЕГДА!',dark,heavy)
    save(key,im)

    # Beaver Built is a playful in-world manufacturer logo. The Russian
    # equivalent retains the two angled lines, dark fill and cream outline.
    key='resources.assets_592'; im=Image.new('RGBA',load(key).size)
    for txt,w,h,px,py in [('БОБРО',51,12,4,0),('СТРОЙ',43,12,10,17)]:
        letters=stamp_mask(txt,serif,w,h).rotate(8,Image.Resampling.NEAREST,expand=True)
        canvas=Image.new('L',im.size);canvas.paste(letters,(px,py))
        im.paste((100,89,80,255),(0,0,*im.size),canvas.filter(ImageFilter.MaxFilter(5)))
        im.paste((202,196,172,255),(0,0,*im.size),canvas.filter(ImageFilter.MaxFilter(3)))
        im.paste((100,89,80,255),(0,0,*im.size),canvas)
    save(key,im)
    key='sharedassets0.assets_126'; im=load(key)
    im.paste(paper,(3,3,38,22)); im.paste(gold,(4,3,36,9)); im.paste(gold,(4,12,36,19))
    draw(im,(4,3,36,10),'НАШ',dark,font)
    draw(im,(4,12,36,20),'Discord!',dark,font)
    erase_matching(im,(52,1,70,8),{(221,207,153),(237,230,203)},(185,122,96,255))
    draw(im,(52,1,70,8),'НОВ.',(221,207,153,255))
    # Preserve bullets, dotted divider lines, paper grain and curved arrow.
    for box,txt in [((10,28,57,35),'ОБЩЕНИЕ'),((10,38,57,45),'ОТЧЁТЫ'),
                    ((10,48,57,55),'ОБ ОШИБКАХ'),((10,58,66,65),'НОВОСТИ')]:
        erase_matching(im,box,{dark[:3]},paper)
        draw(im,box,txt,dark,font)
    save(key,im)

    # Sorting instructions, original measurements and button diagrams preserved.
    for sid,y,sx in [(393,43,60),(495,50,41)]:
        key=f'resources.assets_{sid}'; im=load(key)
        # Clear only label inside rectangular table header.
        im.paste((49,52,50,0),(6,y,89,y+6))
        draw(im,(8,y,87,y+6),'ВЫБОР АЛГОРИТМА',(49,52,50,255),font)
        # SORT button label, leave border intact.
        im.paste((49,52,50,0),(sx,23,sx+15,27))
        im.paste((49,52,50,255),(sx,23,sx+15,27),block_mask('СОРТ',15,4))
        save(key,im)
    key='resources.assets_733'; im=load(key)
    for box,txt in [((0,0,35,6),'БУНКЕР'),((0,26,42,33),'СОРТИРОВКА'),
                    ((0,62,42,69),'ВЫХОД')]:
        im.paste((49,52,50,0),box); draw(im,box,txt,(49,52,50,255),font,align='left')
    im.paste((49,52,50,0),(51,39,66,43))
    im.paste((49,52,50,255),(51,39,66,43),block_mask('СОРТ',15,4))
    save(key,im)

    # Glue 'B' Gone is an in-world brand: retain brand lettering, translate controls.
    key='resources.assets_651'; im=load(key)
    for box,txt in [((62,54,85,62),'ПАР'),((61,63,85,72),'СНЯТИЕ')]:
        erase_matching(im,box,{(177,172,150)},(177,172,150,0))
        draw(im,box,txt,(177,172,150,255),font)
    save(key,im)

    # End Day: remove lettering by sampling neighbouring wood grain in each row.
    key='sharedassets4.assets_146'; im=load(key); orig=im.copy()
    for y in range(38,104):
        for x in range(22,99):
            c=orig.getpixel((x,y))
            if c[3] and max(c[:3])<83:
                candidates=[(abs(px-x),orig.getpixel((px,y))) for px in range(7,111)
                    if orig.getpixel((px,y))[3] and max(orig.getpixel((px,y))[:3])>=88]
                if candidates: im.putpixel((x,y),min(candidates,key=lambda v:v[0])[1])
    for box,txt in [((19,39,99,66),'КОНЕЦ'),((29,70,89,97),'ДНЯ')]:
        draw(im,box,txt,(69,58,49,255),serif)
    save(key,im)

    # Postcard 5 also has a slanted EXPEDITED print. Restore the exact same
    # paper area from postcard 4, then use the translated stamp silhouette.
    key='sharedassets8.assets_2'; im=Image.open(dest/(key+'.png')).convert('RGBA')
    clean=load('sharedassets3.assets_3')
    im.paste(clean.crop((201,154,309,212)),(201,154))
    mark=Image.open(dest/'resources.assets_323.png').convert('RGBA')
    mark=mark.resize((106,30),Image.Resampling.NEAREST)
    mark=mark.rotate(17,Image.Resampling.NEAREST,expand=True)
    mark=mark.crop(mark.getbbox())
    mark=mark.resize((107,56),Image.Resampling.NEAREST)
    # Match the blue-grey ink in the original, retaining paper address lines.
    im.paste((78,84,99,255),(201,155,308,211),mark.getchannel('A'))
    save(key,im)

    # Help illustration is a baked screenshot. Restore text pixels only; do not
    # repaint the price table, the maps, town markers, routes or package art.
    key='sharedassets4.assets_129'; im=load(key)
    def remove_dark(box, threshold=150, polygon=None):
        x,y,r,b=box; crop=im.crop(box); w,h=crop.size
        permitted=Image.new('L',(w,h),255)
        if polygon is not None:
            permitted=Image.new('L',(w,h)); ImageDraw.Draw(permitted).polygon([(px-x,py-y) for px,py in polygon],fill=255)
        old=crop.copy(); targets=set()
        for py in range(h):
            for px in range(w):
                c=old.getpixel((px,py))
                if permitted.getpixel((px,py)) and max(c[:3])<threshold and c[2]-c[0]<10:
                    targets.add((px,py))
        for px,py in targets:
            # Nearest light/blue original pixel in the same texture; never smear
            # an already modified pixel. The small deterministic offset retains
            # the paper's original noisy palette.
            nearest=None
            for dist in range(1,13):
                candidates=[]
                for dy in range(-dist,dist+1):
                    dx=dist-abs(dy)
                    for nx in {px-dx,px+dx}:
                        ny=py+dy
                        if 0<=nx<w and 0<=ny<h and (nx,ny) not in targets and permitted.getpixel((nx,ny)):
                            c=old.getpixel((nx,ny))
                            if max(c[:3])>=threshold or c[2]-c[0]>=10:
                                candidates.append(c)
                if candidates:
                    nearest=candidates[(px*13+py*7)%len(candidates)]; break
            if nearest:crop.putpixel((px,py),nearest)
        im.paste(crop,(x,y))
    def paint_noisy(mask,x,y,color=(57,51,43)):
        for py in range(mask.height):
            for px in range(mask.width):
                if mask.getpixel((px,py)):
                    d=(px*13+py*29+px*py)%13-6
                    im.putpixel((x+px,y+py),tuple(max(0,min(255,c+d)) for c in color)+(255,))
    def screenshot_text(erase_box, text, draw_box=None, color=(57,51,43), face=None):
        remove_dark(erase_box,threshold=175 if erase_box[0]<750 else 150)
        x,y,r,b=draw_box or erase_box
        if face:
            mask=stamp_mask(text,face,r-x,b-y)
        else:
            mask=block_mask(text.upper(),r-x,b-y)
        paint_noisy(mask,x,y,color)
    for erase,txt,drawbox in [
        ((132,592,213,618),'ДИАПАЗОН',(111,595,233,615)),
        ((117,628,229,655),'ВЕСА (Г)',(123,631,224,651)),
        ((290,583,375,611),'ЦЕНА',(302,587,363,607)),
        ((436,583,715,611),'ПО РЕГИОНУ ($)',(443,587,710,607)),
        ((275,622,376,644),'ГАРДОНИЯ',(270,626,380,641)),
        ((270,649,378,670),'И ВЕРБУА',(277,652,374,666)),
        ((440,622,505,643),'О-ВА',(448,626,496,640)),
        ((439,649,505,669),'ТЕЙТОР',(438,652,505,667)),
        ((549,622,590,643),'НЬЮ-', (544,626,596,640)),
        ((534,649,608,670),'СИМКО',(538,652,604,667)),
        ((622,635,710,656),'УРОВИЦЕ',(621,638,711,653)),
        ((320,970,379,989),'* СМ.',(323,974,373,986)),
        ((438,970,674,990),'СЛЕДУЮЩУЮ СТРАНИЦУ',(440,973,673,987)),
    ]: screenshot_text(erase,txt,drawbox)
    for erase,txt,drawbox in [
        ((1342,564,1433,592),'Тронно',(1344,568,1430,589)),
        ((1701,556,1789,584),'Яшке',(1705,559,1783,579)),
        ((1417,602,1547,631),'Порт-Дебит',(1408,606,1543,627)),
        ((1230,661,1302,689),'В. Зед',(1233,665,1300,685)),
        ((1371,675,1445,705),'З. Зед',(1374,679,1442,701)),
        ((1722,676,1800,704),'Эйдан',(1725,680,1797,702)),
        ((1842,730,1901,758),'Ниск',(1844,734,1900,754)),
        ((1406,815,1509,842),'Люсинда',(1408,819,1506,839)),
        ((1544,836,1667,864),'Порт-Сиан',(1546,840,1663,861)),
        ((1166,858,1284,886),'Сент-Леон',(1168,862,1284,883)),
        ((1800,857,1892,885),'Раффало',(1802,861,1890,881)),
        ((1454,896,1562,924),'Фионтар',(1458,900,1559,921)),
        ((1670,910,1785,938),'Порт-Зи',(1673,914,1782,934)),
        ((1266,946,1363,975),'Фортье',(1270,950,1360,971)),
    ]: screenshot_text(erase,txt,drawbox,face=font)
    screenshot_text((1580,977,1856,991),"МОРСКИЕ ПОЧТОВЫЕ МАРШРУТЫ, ЛЕТО '72",(1580,981,1852,987))

    # Rotated NEXT board. Its polygon excludes surrounding dark wooden frame.
    remove_dark((40,478,177,524),threshold=123,polygon=[(43,495),(169,478),(174,506),(48,523)])
    mask=block_mask('ДАЛЕЕ',127,20).rotate(8,Image.Resampling.NEAREST,expand=True)
    paint_noisy(mask,43,481,(53,39,29))

    # Preserve address numbers and identity, transliterate the printed address.
    remove_dark((844,576,1068,690),threshold=218,polygon=[(849,604),(1049,577),(1060,658),(861,686)])
    label=Image.new('L',(198,75))
    for j,line in enumerate(['Г-ЖА ЭЛЕН БЕРНЬЕ','УЛ. ЛАНГЛУА, 29','СЕНТ-ЛЕОН','ВЕРБУА']):
        w=min(194, len(line)*10)
        label.paste(block_mask(line,w,13),(0,j*20))
    label=label.rotate(8,Image.Resampling.NEAREST,expand=True)
    paint_noisy(label,847,584,(99,90,70))
    # Scale unit only; the illustrative 390 measurement is unchanged.
    scale=im.crop((999,941,1021,971)); source=scale.copy()
    for py in range(scale.height):
        for px in range(scale.width):
            if max(source.getpixel((px,py))[:3])>78:
                choices=[(abs(nx-px),source.getpixel((nx,py))) for nx in range(scale.width)
                         if max(source.getpixel((nx,py))[:3])<69]
                if choices: scale.putpixel((px,py),min(choices,key=lambda p:p[0])[1])
    im.paste(scale,(999,941)); paint_noisy(block_mask('Г',13,17),1003,945,(111,110,91))
    save(key,im)
    additional_replacements(out)


def additional_replacements(out):
    """Localize the extra raster text identified by the exhaustive visual audit."""
    from math import cos, sin, radians, hypot
    src, dest = out/'originals', out/'ru'
    audit = out/'audit'
    masks = audit/'masks'
    masks.mkdir(parents=True, exist_ok=True)
    font = out.parent/'fonts'/'basis33.ttf'
    evidence = []
    def key(n, file='resources.assets'):
        return f'{file}_{n}'
    def load(k):
        return Image.open(src/(k+'.png')).convert('RGBA')
    def allowed(im, boxes=()):
        m=Image.new('L',im.size)
        d=ImageDraw.Draw(m)
        for x,y,r,b in boxes:
            d.rectangle((x,y,r-1,b-1),fill=255)
        return m
    def finish(k, im, permit, description):
        orig=load(k)
        assert im.size==orig.size
        diff=ImageChops.difference(orig,im)
        actual=Image.new('L',im.size)
        for c in diff.split():
            actual=ImageChops.lighter(actual,c)
        actual=actual.point(lambda n:255 if n else 0)
        if ImageChops.multiply(actual,ImageChops.invert(permit)).getbbox():
            raise ValueError(f'Pixel change outside permitted region: {k}')
        if not actual.getbbox():
            raise ValueError(f'Empty localization: {k}')
        im.save(dest/(k+'.png'))
        permit.save(masks/(k+'.png'))
        evidence.append(dict(key=k,description=description,size=list(im.size),
                             source_sha256=hashlib.sha256((src/(k+'.png')).read_bytes()).hexdigest(),
                             changed_pixels=actual.histogram()[255],
                             alpha_changed=ImageChops.difference(orig.getchannel('A'),im.getchannel('A')).histogram()[0]!=im.width*im.height))
    def centered(im, box, txt, ink, height=5, compact=True):
        x,y,r,b=box
        if compact:
            m=tiny_mask(txt,r-x)
            if m.height!=height:
                m=m.resize((m.width,height),Image.Resampling.NEAREST)
        else:
            m=block_mask(txt,r-x,height)
        px=x+(r-x-m.width)//2; py=y+(b-y-m.height)//2
        assert px>=x and py>=y
        im.paste(ink,(px,py,px+m.width,py+m.height),m)
    def erase_color(im, box, old, new):
        x,y,r,b=box
        for py in range(y,b):
            for px in range(x,r):
                if im.getpixel((px,py))==old:
                    im.putpixel((px,py),new)
    def clean_noise(im, box, threshold, max_distance=12):
        # Restrict restoration to dark letter pixels; use a nearby clean paper
        # pixel from the same row first so printed horizontal rules survive.
        original=im.copy()
        x,y,r,b=box
        for py in range(y,b):
            for px in range(x,r):
                if max(original.getpixel((px,py))[:3])>=threshold:
                    continue
                candidates=[]
                for dy in (0,-1,1,-2,2,-3,3):
                    ny=py+dy
                    if not 0<=ny<original.height: continue
                    for dx in range(-max_distance,max_distance+1):
                        nx=px+dx
                        if not 0<=nx<original.width:continue
                        c=original.getpixel((nx,ny))
                        if c[3]==255 and max(c[:3])>=threshold+25:
                            candidates.append((abs(dx)+3*abs(dy),c))
                    if candidates and dy==0:break
                if candidates:
                    im.putpixel((px,py),min(candidates,key=lambda a:a[0])[1])

    paper=(188,183,165,255); muted=(166,162,150,255)
    for n in (293,300,585):
        k=key(n); im=load(k)
        box=(21,3,56,8) if n!=585 else (40,2,75,15)
        erase_color(im,box,muted,paper)
        if n==585:
            m=tiny_mask('ОТКРЫТКА',32).rotate(8,Image.Resampling.NEAREST,expand=True)
            x=40+(35-m.width)//2; y=3
            im.paste(muted,(x,y,x+m.width,y+m.height),m)
        else:
            centered(im,box,'ОТКРЫТКА',muted)
        finish(k,im,allowed(im,[box]),'POSTCARD')

    # Two narrow seals with unchanged frame pixels.
    k=key(392); im=load(k); ink=(124,69,69,255)
    boxes=[(5,3,31,8),(4,9,32,14)]
    for box,txt in zip(boxes,['ПОСЛ.','УВЕД.']):
        im.paste((124,69,69,0),box)
        centered(im,box,txt,ink)
    finish(k,im,allowed(im,boxes),'FINAL NOTICE')
    k=key(628); im=load(k); box=(4,4,45,17); ink=(88,54,54,255)
    im.paste((88,54,54,0),box)
    centered(im,box,'ОТКАЗ',ink,13,False)
    finish(k,im,allowed(im,[box]),'REJECT')
    k=key(402); im=load(k)
    im.paste((31,35,45,0),(0,0,*im.size))
    centered(im,(0,0,*im.size),'МАСШТ. НАКЛ.',(31,35,45,255))
    finish(k,im,allowed(im,[(0,0,*im.size)]),'LABEL ZOOM')
    k=key(429); im=load(k); ink=(177,172,150,255)
    boxes=[(4,4,40,15),(4,17,40,28)]
    for box,txt in zip(boxes,['ПУСТАЯ','СТР.']):
        im.paste((177,172,150,0),box)
        centered(im,box,txt,ink,11,False)
    finish(k,im,allowed(im,boxes),'BLANK PAGE')

    # All catalog titles share a legible 4-by-7 condensed pixel design.
    # This avoids collapsing 5x7 outlines when fitting seven Russian letters
    # in the original 36px QUEST lettering area.
    condensed={
        'М':'10001 11011 10101 10001 10001 10001 10001',
        'А':'0110 1001 1001 1111 1001 1001 1001',
        'Р':'1110 1001 1001 1110 1000 1000 1000',
        'К':'1001 1010 1100 1100 1010 1001 1001',
        'И':'1001 1001 1011 1011 1101 1101 1001',
    }
    def catalog_word():
        m=Image.new('L',(36,7)); off=0
        for c in 'МАРКАМИ':
            for y,row in enumerate(condensed[c].split()):
                for x,v in enumerate(row):
                    if v=='1':m.putpixel((off+x,y),255)
            off+=len(condensed[c].split()[0])+1
        return m.resize((36,14),Image.Resampling.NEAREST)
    for n,box,color in [(304,(0,9,38,23),(35,36,35,255)),(536,(27,13,63,28),(35,36,35,255)),(643,(18,11,57,26),(255,255,255,255))]:
        k=key(n); im=Image.open(dest/(k+'.png')).convert('RGBA')
        # For previously localized artwork allow all existing first-pass text
        # regions; the new pass changes only the central word.
        x,y,r,b=box; im.paste((0,0,0,0),box)
        m=catalog_word(); px=x+(r-x-m.width)//2; py=y+(b-y-m.height)//2
        im.paste(color,(px,py,px+m.width,py+m.height),m)
        im.save(dest/(k+'.png'))
    k=key(394); im=load(k); front=Image.open(dest/(key(643)+'.png')).convert('RGBA')
    # Align white drop-shadow mask to the front sprite's localized glyphs,
    # preserving the original right-hand year and horizontal rules.
    boxes=[(16,0,60,10),(17,11,59,27),(0,14,15,22)]
    for box in boxes:
        im.paste((255,255,255,0),box)
        x,y,r,b=box
        a=front.getchannel('A')
        shifted=Image.new('L',im.size); shifted.paste(a,(0,1))
        # Vertical expansion retains the spaces between adjacent glyphs.
        expanded=shifted.copy()
        for dy in (-1,1):
            neighbor=Image.new('L',im.size); neighbor.paste(shifted,(0,dy))
            expanded=ImageChops.lighter(expanded,neighbor)
        m=expanded.crop(box)
        im.paste((255,255,255,255),box,m)
    finish(k,im,allowed(im,boxes),'STAMP QUEST shadow (aligned with localized front)')

    # Four pack artworks, preserving illustration, binding and coloured ribbons.
    cream=(237,230,203,255); red=(185,122,96,255)
    for n,word in [(329,'СЮРПРИЗ'),(428,'ЗИМНИЙ'),(672,'МЕДВ. ОЗ.'),(677,'ХЕЛЛОУИН')]:
        k=key(n); im=load(k)
        bottom=(4,43,52,49); top=(4,4,52,11)
        erase_color(im,bottom,red,cream)
        centered(im,bottom,'НАБОР МАРОК',red)
        boxes=[bottom]
        if n!=329:
            erase_color(im,top,red,cream)
            centered(im,top,'КОЛЛЕКЦИЯ',red)
            boxes.append(top)
        # The ribbon slopes upward approximately 8 degrees. Only recolour
        # pixels inside its original connected band, and leave the artwork alone.
        rgb=(132,143,159,255) if n==329 else (156,82,78,255)
        lettering=(47,55,70,255) if n==329 else (204,168,123,255)
        band=Image.new('L',im.size)
        for py in range(21,33):
            runs=[]; run=[]
            for px in range(5,52):
                if im.getpixel((px,py)) in (rgb,lettering):
                    run.append(px)
                elif run:
                    runs.append(run); run=[]
            if run:runs.append(run)
            runs=[r for r in runs if any(im.getpixel((px,py))==rgb for px in r)]
            if not runs:continue
            for px in max(runs,key=len):
                band.putpixel((px,py),255)
                if im.getpixel((px,py))==lettering:im.putpixel((px,py),rgb)
        m=tiny_mask(word,37)
        px=(im.width-m.width)//2
        for xx in range(m.width):
            tx=px+xx
            ys=[y for y in range(21,33) if band.getpixel((tx,y))]
            if not ys:continue
            py=(min(ys)+max(ys)-m.height+1)//2
            for yy in range(m.height):
                ty=py+yy
                if m.getpixel((xx,yy)) and band.getpixel((tx,ty)):
                    im.putpixel((tx,ty),lettering)
        permit=ImageChops.lighter(allowed(im,boxes),band)
        finish(k,im,permit,'Collector/mystery pack lettering')

    k=key(433); im=load(k); box=(4,37,39,43); ink=(116,125,98,255)
    erase_color(im,box,ink,cream)
    centered(im,box,'МЕДВ. ОЗ.',ink)
    finish(k,im,allowed(im,[box]),'BEAR LAKE')

    # Retain denomination, flower art, border and rotated variant exactly.
    cents={'Ц':['101','101','111'],'Е':['111','110','111'],
           'Н':['101','111','101'],'Т':['111','010','010'],'.':['0','0','1']}
    for n,ink in [(497,(70,78,99,255)),(533,(103,60,60,255))]:
        k=key(n); im=load(k); box=(3,34,23,37)
        im.paste(ink,box)
        m=Image.new('L',(17,3)); off=0
        for c in 'ЦЕНТ.':
            for y,row in enumerate(cents[c]):
                for x,v in enumerate(row):
                    if v=='1':m.putpixel((off+x,y),255)
            off+=len(cents[c][0])+1
        im.paste(cream,(5,34,22,37),m)
        finish(k,im,allowed(im,[box]),'CENTS, number 75 preserved')
    k=key(618)
    im=Image.open(dest/(key(497)+'.png')).convert('RGBA').rotate(270,expand=True)
    permit=allowed(load(key(497)),[(3,34,23,37)]).rotate(270,expand=True)
    finish(k,im,permit,'CENTS, rotated variant')

    # The NEW variant of the gilded postage note differs from the already
    # translated version only at the badge and subtle paper details.
    k=key(499); im=load(k); translated=Image.open(dest/(key(419)+'.png')).convert('RGBA')
    boxes=[(2,2,38,18),(2,40,59,57),(41,1,59,9)]
    for box in boxes[:2]:im.paste(translated.crop(box),box)
    erase_color(im,boxes[2],(221,207,153,255),(185,122,96,255))
    centered(im,boxes[2],'НОВ.',(221,207,153,255))
    finish(k,im,allowed(im,boxes),'Gilded postage NEW note')

    # Map title lettering on the two folded map thumbnails (same region).
    for n in (596,606):
        k=key(n); im=load(k); box=(45,28,98,36)
        clean_noise(im,box,110)
        centered(im,box,'НЬЮ-СИМКО',(49,52,50,255),7)
        finish(k,im,allowed(im,[box]),'NEW SIMCOE')

    # In-world poster: preserve illustration, palette, border and star field.
    k=key(711); im=load(k)
    boxes=[(19,4,83,13),(51,16,75,22),(51,25,83,36)]
    for box in boxes:
        erase_color(im,box,(156,82,78,255),(35,36,35,255))
        erase_color(im,box,(204,168,123,255),(35,36,35,255))
    for box,txt,w,h in [(boxes[0],'ДРУИД',49,8),(boxes[2],'ВЗГЛЯД',30,9)]:
        x,y,r,b=box; mask=block_mask(txt,w,h); px=x+(r-x-w)//2; py=y
        im.paste((204,168,123,255),(px,py+1,px+w,py+h+1),mask)
        im.paste((156,82,78,255),(px,py,px+w,py+h),mask)
    centered(im,boxes[1],'И',(204,168,123,255))
    finish(k,im,allowed(im,boxes),'THE DRUID & THE GAZE')

    # National patch: preserve maple leaf and stitched edge; arc individual
    # glyphs along the original dark lettering annulus.
    k=key(30,'sharedassets1.assets'); im=load(k)
    permit=Image.new('L',im.size)
    dark=(57,62,46,255)
    for y in range(im.height):
        for x in range(im.width):
            radius=hypot(x-28,y-28)
            if 15.5<=radius<=25:
                permit.putpixel((x,y),255)
                if im.getpixel((x,y))==dark: im.putpixel((x,y),cream)
    for words,top in [('С ЛЮБОВЬЮ',True),('ИЗ КАНАДЫ',False)]:
        for i,c in enumerate(words):
            a=(-145+110*i/(len(words)-1)) if top else (145-110*i/(len(words)-1))
            m=tiny_mask(c)
            px=round(28+20.5*cos(radians(a))-m.width/2)
            py=round(28+20.5*sin(radians(a))-m.height/2)
            for yy in range(m.height):
                for xx in range(m.width):
                    if m.getpixel((xx,yy)) and permit.getpixel((px+xx,py+yy)):
                        im.putpixel((px+xx,py+yy),dark)
    finish(k,im,permit,'WITH LOVE FROM CANADA')

    # Full illustrated postcard on the credits/selection screen. Preserve
    # stamps, postal cancellation, paw print, ruling, address number.
    k=key(35,'sharedassets1.assets'); im=load(k); ink=(70,78,79,255)
    boxes=[(103,10,198,30),(19,54,122,66),(19,68,124,80),(19,82,124,94),
           (147,80,274,100),(147,110,211,125)]
    erase_boxes=boxes[:4]+[(147,80,224,107),(237,80,274,97),boxes[5]]
    for box in erase_boxes:clean_noise(im,box,135)
    def natural_label(box,txt,face,height,align='left'):
        x,y,r,b=box
        f=ImageFont.truetype(str(face),64); raw=f.getbbox(txt)
        w=min(r-x,max(1,round((raw[2]-raw[0])*height/max(1,raw[3]-raw[1]))))
        m=stamp_mask(txt,face,w,height)
        px=x if align=='left' else x+(r-x-w)//2
        py=y+(b-y-height)//2
        im.paste(ink,(px,py,px+w,py+height),m)
    natural_label(boxes[0],'ОТКРЫТКА',font,14,'center')
    for box,txt in zip(boxes[1:4],['Н. Бас','21, Бич-лейн','Торонто, Онт.']):
        natural_label(box,txt,font,10)
    script=Path(os.environ.get('WINDIR',r'C:\Windows'))/'Fonts'/'segoesc.ttf'
    if not script.is_file():script=font
    natural_label(boxes[4],'Я нашёл БОЛЬШУЮ',script,14)
    natural_label(boxes[5],'палку',script,11)
    finish(k,im,allowed(im,boxes+erase_boxes),'POSTCARD, address, I found BIG stick')

    # Physical buttons on postage remover, original colour and border.
    for n,txt,ink in [(81,'ПАР',(121,94,63,255)),(204,'СНЯТИЕ',(124,69,69,255))]:
        k=key(n,'sharedassets4.assets'); im=load(k)
        box=(2,1,im.width-2,8)
        erase_color(im,box,ink,(39,32,28,255))
        centered(im,box,txt,ink)
        finish(k,im,allowed(im,[box]),'STEAM/SCRAPE button')

    (audit/'additional_mask_checks.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Additional mask-verified PNGs: {len(evidence)}')


def audit_all(env, out):
    """Create contact sheets for every Sprite and every nonempty Texture2D."""
    audit=out/'audit'
    audit.mkdir(exist_ok=True)
    for kind in ('Sprite','Texture2D'):
        objects=sorted((o for o in env.objects if o.type.name==kind),
                       key=lambda o:(o.assets_file.name,o.path_id))
        rows=[]
        for start in range(0,len(objects),60):
            sheet=Image.new('RGB',(1000,1200),(115,115,115))
            draw=ImageDraw.Draw(sheet)
            for i,obj in enumerate(objects[start:start+60]):
                data=obj.read()
                x=i%5*200; y=i//5*100
                label=f'{start+i} {obj.path_id} {data.m_Name[:25]}'
                if kind=='Texture2D' and (not data.m_Width or not data.m_Height):
                    rows.append(dict(file=obj.assets_file.name,id=obj.path_id,name=data.m_Name,
                                     size=[data.m_Width,data.m_Height],status='empty font atlas'))
                    label+=' (empty)'
                else:
                    im=data.image.convert('RGBA')
                    rows.append(dict(file=obj.assets_file.name,id=obj.path_id,name=data.m_Name,
                                     size=list(im.size),status='decoded'))
                    im.thumbnail((190,75),Image.Resampling.NEAREST)
                    sheet.paste(im,(x+(200-im.width)//2,y),im)
                draw.text((x+2,y+76),label,fill='white')
            sheet.save(audit/f'{kind}_{start//60:02}.png')
        (audit/f'{kind}.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
        print(f'{kind}: {len(rows)}, decoded {sum(r["status"]=="decoded" for r in rows)}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--game-data', type=Path, default=Path(os.environ['USERPROFILE'])/'Desktop'/"Peggy's Post"/"Peggy's Post_Data")
    parser.add_argument('--replace', action='store_true', help='also generate Russian PNGs')
    parser.add_argument('--audit-all', action='store_true', help='enumerate all sprites and nonempty textures, create contact sheets')
    args = parser.parse_args()
    out = Path(__file__).resolve().parents[1]/'assets'/'textures'
    originals = out/'originals'
    originals.mkdir(parents=True, exist_ok=True)
    manifest = []
    env = UnityPy.load(str(args.game_data))
    if args.audit_all: audit_all(env,out)
    for obj in env.objects:
        if obj.type.name != 'Sprite' or obj.path_id not in IDS.get(obj.assets_file.name, []):
            continue
        data = obj.read()
        atlas = data.m_RD.texture
        tex = atlas.deref()
        key = f'{obj.assets_file.name}_{obj.path_id}'
        im = data.image.convert('RGBA')
        im.save(originals/f'{key}.png')
        manifest.append(dict(key=key, sprite_file=obj.assets_file.name, sprite_id=obj.path_id, name=data.m_Name,
                             texture_file=tex.assets_file.name, texture_id=tex.path_id, texture_name=tex.read().m_Name,
                             width=im.width, height=im.height))
    manifest.sort(key=lambda m:(m['sprite_file'],m['sprite_id']))
    (out/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Extracted {len(manifest)}/{sum(map(len,IDS.values()))} sprites')
    if args.replace: replacements(out)
    return int(len(manifest)!=sum(map(len,IDS.values())))

if __name__ == '__main__':
    raise SystemExit(main())
