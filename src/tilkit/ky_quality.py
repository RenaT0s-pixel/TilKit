"""Conservative, explainable Kyrgyz language heuristics; not a trained classifier."""
import re
import unicodedata
from functools import lru_cache

HOMOGLYPHS = dict(zip("AaBbCcEeHhKkMmOoPpTtXxYy", "АаВвСсЕеНнКкМмОоРрТтХхУу"))
HOMOGLYPHS.update({"ѳ":"ө","Ѳ":"Ө","ӊ":"ң","Ӊ":"Ң","ɵ":"ө","Ɵ":"Ө",
                   "ӈ":"ң","Ӈ":"Ң","ο":"о","Ο":"О",
                   "α":"а","Α":"А","ε":"е","Ε":"Е","κ":"к","Κ":"К",
                   "ρ":"р","Ρ":"Р","τ":"т","Τ":"Т","χ":"х","Χ":"Х",
                   "Β":"В","Μ":"М","Η":"Н"})
AMBIGUOUS = frozenset("bBhHtYyν")
FOREIGN = frozenset("әғқұіһәӘҒҚҰІҺӘ")

# Locally authored lexical cues, not CLDR edits or a validated frequency list.
KY_WORDS = frozenset("""
мен сен ал биз силер алар кыргыз кыргызча тили тил бул ошол жана менен үчүн учун эмес бар жок
эмне кантип кайда кандай ким качан канча нече эмнеге бир эки үч уч төрт беш алты жети сегиз тогуз он
көп коп аз деген керек болот болуп жатат жакшы жаман салам шаар борбор мекен билим китеп уйрон үйрөн
суу алма менин сеники бүгүн бугун жыл күнү куну үй бүлө уй було кечээ эртең азыр мурда кийин эми анда
мында ошондо дайым али кээде эч дагы жөн гана тууралуу жөнүндө карай чейин бери аркылуу
баары бардык ар бирөө башка өз өзүң менчик жаңы эски чоң кичине узун кыска бийик жапыз катуу жумшак
ысык суук жылуу салкын таза кир ак кара көк кызыл сары жашыл күрөң боз жарык караңгы кең тар тез жай
оң сол түз туура жалган чын оңой кыйын кымбат арзан бай кедей ачка ток тынч кооз сулуу таттуу ачуу
кычкыл туздуу кургак нымдуу тегерек жалпак жаш кары жашоо өмүр убакыт саат мүнөт күн түн таң кеч
ай апта жума дүйшөмбү шейшемби шаршемби бейшемби ишемби жекшемби жаз жай күз кыш кар жаан шамал
булут асман жер тоо таш талаа жайлоо токой бак дарак гүл чөп дарыя көл булак деңиз кум топурак
жол көчө айыл кыштак мамлекет өлкө эл киши адам бала кыз уул ата апа эне эже аке ини карындаш
сиңди чоңата чоңэне небере тууган кошуна дос жолдош жубай үйбүлө үй-бүлө мугалим окуучу студент
мектеп сабак класс окуу жазуу сан эсеп суроо жооп сөз сүйлөм тамга дептер калем барак
сумка такта отургуч үстөл эшик терезе чатыр дубал бөлмө короо ашкана төшөк керебет килем күзгү
кийим баштык бут кийиз чапан көйнөк шым байпак калпак топчу жип кол баш көз чач кулак мурун ооз
тиш жүрөк боор кан бет мойун далы манжа дене ийин алакан тамак нан чай сүт эт жумуртка май туз
кант бал жемиш өрүк алмурут жүзүм дарбыз коон шабдалы сабиз пияз капуста картошка күрүч ун буудай
арпа балык кой эчки уй жылкы төө ит мышык куш тоок өрдөк каз коён түлкү карышкыр аюу арстан
жылан чычкан чиркей чымын балта бычак кашык чыны табак казан челек чайнек меш от күл көмүр
унаа машина автобус учак поезд кеме дөңгөлөк бекет базар дүкөн акча сом тыйын баа соода
эмгек жумуш иш кесип дарыгер оорукана дары денсоолук жардам майрам туулган той белек ыр бий оюн
спорт топ шахмат өнөр сүрөт үн музыка маалымат жаңылык кат гезит кабар телефон компьютер байланыш
интернет тармак тиркеме баракча ой максат кыял үмүт ийгилик тажрыйба чечим ишеним чындык эркиндик
адилеттик урмат мээрим сүйүү кубаныч кайгы коркуу уят ачуулануу күч ырахат ынтымак биримдик
китепкана университет бакча борбордук коом жыйын кеңеш мыйзам укук милдет жоопкерчилик тартип
коопсуздук сактоо өнүгүү өзгөрүү өсүү куруу жаратуу жасоо алуу берүү айтуу көрүү угуу билүү
түшүнүү оку жаз сүйлө бар кел кет жүр тур отур жат ал бер айт көр ук бил түшүн жаса иште
ойло кара күт тап жогот ач жап сал кой ич же жуу жууп бышыр айда уч чурка бас ойно күл ыйла
танда башта бүт бүтүр улант кир чык түш чык көтөр алып жибер жөнөт тос сура үйрөт үйрөн
жатта сана эсепте тааны тааныш чогулт жардамдаш сүй күттүр кошул төлө сатып сат жыйна тазала
бышты келди кетти барды жатты турат болчу болду эмес экен эле болсун болобу барам келем кетем
барамбы кылам кылды кылат жасады жасайт окуйт жазат сүйлөйт айдайт бышырды бышырат жаады жаайт
барышты келишти алышты көрүштү окушту иштейт жашайт жашады сүйөт күтөт билем билбейм көрдүм
угуп жазып окуп сүйлөп барып келип туруп отуруп жатып алып берип айтып көрүп чыгат кирет
жетет калат калып чогуу жалгыз өзгөчө мүмкүн так толук чамалуу болжол себеп натыйжа пайда
артык кем тобокел өзгөчөлүк эреже мисал түшүнүк суроо-жооп байкоо изилдөө сыноо текшерүү
кыргызстан бишкек ош баткен нарын талас жалалабад каракол
""".split())
# Some stems are pan-Turkic; Kazakh-specific spelling must take precedence.
KK_WORDS=frozenset("""
мен сен ол біз сіз олар қазақ қазақша тілі және үшін емес бар жоқ қалай қандай үй кітап
қала ауыл мектепке балалар бүгін ертең кеше ауа райы жаңбыр жауды жұмыс жұмысқа оқиды оқушы
сабақ мұғалім өмір адам адамдар сәлем рахмет үлкен кіші жақсы жаман жылы суық әдемі көп аз
бір екі үш төрт бес алты жеті сегіз тоғыз он теңге ақша әке ана қарындас дос жол жаңа ескі
уақыт күн түн таң кеш тұрады барады келеді кетті барды болып жатыр жатырмын жақсы көремін
мемлекет ел әлем жаңалық көшеде тамақ нан шай ет су көл тау дала жаз қыс көктем күз
""".split())
RU_WORDS=frozenset("""
я ты он она мы вы они это вот не на в и с по для что как русский изучаю киргизский кыргызский
язык учу город столица спасибо привет слово книга где когда почему потому чтобы если или но а
у от до за из под над о об про через между около после перед без при ко мне тебе себе нас вас
моя мой моё мои твой наша наш ваши этот эти эта тот те та здесь там сегодня вчера завтра сейчас
очень уже ещё еще только тоже даже всегда иногда никогда потом сначала каждый весь вся всё все
нужно можно нельзя будет были было был есть нет хочу хочет могу может должен знаю думаю сказал
пошёл пришёл пришла работает работа семья друзья школа учитель ученики дети ребёнок человек люди
дом дома улица магазине магазин рынок хлеб вода дождь снег холодно тепло утром вечером ночью
сегодняшний книга читаю читает пишет писать читать говорить учиться нравится люблю зовут годы
день месяц время деньги автобус машина университет студент учится поехал приехал купил приготовил
хороший плохой новый старый большой маленький интересный вопросы ответы пожалуйста здравствуйте
погода вчерашний вместе рядом далеко близко много мало хорошо плохо быстро медленно почему
""".split())
EN_WORDS=frozenset("""
i you he she we they the a an is are was were be been learn kyrgyz language and of to in with hello
this that these those it its my your his her our their do does did not no yes can could will would
shall should have has had for from on at by as about if because but or so there here when where what
who why how today yesterday tomorrow morning evening night school work home family children book
read write study play walk go went come came want need like love live city country weather time
day year new old big small good bad many much more less very after before thank thanks happy
""".split())
KY_SUFFIXES=("ышты","ишти","ушту","үштү","шты","шти","лар","лер","лор","лөр","дар","дер","дор","дөр",
             "тар","тер","тор","төр","нын","нин","нун","нүн","дын","дин","дун","дүн","тын","тин","тун","түн",
             "дагы","деги","ларга","лерге","дардын","дердин","ды","ди","ду","дү","ты","ти",
             "ту","тү","га","ге","го","гө","ка","ке","ко","кө","да","де","до","дө","та","те","то","тө",
             "айт","ейт","ойт","үйт","уят","ат","ет","от","өт","ым","им","ум","үм","быз","биз","сың","сиң",
             "ганы","гени","ган","ген","гон","гөн","кан","кен","ып","ип","уп","үп","луу","лүү","сыз","сиз")
KY_SUFFIXES=tuple(sorted(set(KY_SUFFIXES),key=lambda s:(-len(s),s)))
KY_SUFFIX_RE=re.compile(r".{2,}?("+"|".join(map(re.escape,KY_SUFFIXES))+r")$")
RU_SUFFIXES=("ого","его","ый","ий","ться","ешь","ются","ется","лась","лись","ский","ская","ение","ость")
KK_SUFFIXES=("дың","дің","тың","тің","ның","нің","ға","ге","қа","ке","лар","лер","дар","дер","тар","тер",
             "ады","еді","йды","йді","ған","ген","қан","кен","мыз","міз")
KK_SUFFIX_RE=re.compile(r".{2,}?("+"|".join(map(re.escape,sorted(KK_SUFFIXES,key=len,reverse=True)))+r")$")
DOUBLE_VOWELS={"аа","ээ","оо","уу","ыы","өө","үү"}
MISSING={"уйрон":"үйрөн","коп":"көп","тугул":"түгүл","бугун":"бүгүн","учун":"үчүн","було":"бүлө",
         "кун":"күн","конул":"көңүл","жонунд":"жөнүнд","озун":"өзүн/өзүң","уй":"үй"}
UZ_WORDS=frozenset("""
мен сен у биз сиз улар бу шу ва билан учун эмас бор йўқ йук нима қайси қаерда кандай қанча
бугун кеча эртага ҳозир яхшӣ яхши ёмон салом раҳмат рахмат ўзбек узбек ўзбекистон тилини тил
мактаб мактабга китоб китобни ўқийман укийман ўрганяпман ўрганаман бораман келаман келди
борди уйда уйга оила ишлайман ишлайди ишга янгилик янги жуда катта кичик шаҳар шахар
мени менинг сизнинг дўст дуст дўстим болалар овқат сув емоқ ичмоқ қиламан қилади
men sen biz siz ular bu shu va bilan uchun emas bor yoq nima qayerda qanday qancha
bugun kecha ertaga hozir yaxshi yomon salom rahmat ozbek ozbekiston tilini til
maktab maktabga kitob kitobni oqiyman organyapman organaman boraman kelaman
keldi bordi uyda uyga oila ishlayman ishlaydi ishga yangilik yangi juda katta kichik shahar
meni mening sizning dost dostim bolalar ovqat suv qilaman qiladi
""".split())
UZ_UNIQUE=UZ_WORDS-KY_WORDS-KK_WORDS-RU_WORDS-EN_WORDS
UZ_SUFFIX_RE=re.compile(r"(?:япман|япти|япмиз|моқда|моқ|ганман|аман|аманми|yapman|yapti|yapmiz|moqda|moq|amanmi)$")
WORD=re.compile(r"[^\W\d_]+",re.UNICODE)

@lru_cache(maxsize=2048)
def script(ch):
    n=unicodedata.name(ch,"")
    return next((s for s in ("Cyrillic","Latin","Greek") if s.upper() in n),"")

def words(text):
    return [m.group().casefold() for m in WORD.finditer(text)]

@lru_cache(maxsize=65536)
def _token_scores(t):
    ky=ru=kk=en=uz=0.0
    if t in KY_WORDS or t.startswith(("уйрон","үйрөн","кыргыз")):ky+=3
    if t in RU_WORDS:ru+=3.5
    if t in KK_WORDS:kk+=2.5
    if t in EN_WORDS:en+=3
    if t in UZ_UNIQUE:uz+=3.7
    elif t in UZ_WORDS:uz+=.45
    if UZ_SUFFIX_RE.search(t):uz+=3
    uz+=min(2,sum(c in "ўҳ" for c in t))*6
    ky+=min(2,sum(c in "ңөү" for c in t))*1.7
    kk+=min(2,sum(c in "әғқұіһ" for c in t))*5
    ru+=min(2,sum(c in "щъё" for c in t))*3.5
    if len(t)>=4 and any(v in t for v in DOUBLE_VOWELS):ky+=1.8
    # Affixes alone are weak and -ы/-э are not Russian cues. A known stem
    # behind an affix gives stronger evidence than arbitrary endings.
    m=KY_SUFFIX_RE.fullmatch(t)
    if m:ky+=2.5 if t[:-len(m[1])] in KY_WORDS else .65
    if len(t)>=4 and t.endswith(RU_SUFFIXES):ru+=2.0
    m=KK_SUFFIX_RE.fullmatch(t)
    if m:kk+=1.8 if t[:-len(m[1])] in KK_WORDS else .3
    return ky,ru,kk,en,uz

@lru_cache(maxsize=65536)
def token_scripts(t):
    return frozenset(script(c) for c in t)-{""}

KK_MARKER=re.compile("[әғқұіһ]",re.I)
UZ_MARKER=re.compile("[ўҳ]",re.I)
KY_MARKER=re.compile("[өүң]",re.I)
UZ_APOSTROPHE=re.compile(r"[og][’ʻʼ']",re.I)
UZ_LATIN=re.compile("sh|ch",re.I)

@lru_cache(maxsize=65536)
def _token_profile(t):
    sc=token_scripts(t)
    return (*_token_scores(t), (1 if "Cyrillic" in sc else 0)|(2 if "Latin" in sc else 0))

SENTENCE_GAP=re.compile(r"(?<=[.!?…]) +")
def sentence_parts(text):
    start=0
    for m in SENTENCE_GAP.finditer(text):
        yield start,text[start:m.start()]
        start=m.end()
    yield start,text[start:]

def token_total(tokens):
    ky=ru=kk=en=uz=0.0;scripts=0;uz_unique=False
    for t in tokens:
        a,b,c,d,e,bits=_token_profile(t);ky+=a;ru+=b;kk+=c;en+=d;uz+=e;scripts|=bits
        uz_unique=uz_unique or t in UZ_UNIQUE
    return ky,ru,kk,en,uz,scripts,uz_unique

def classify_total(text,totals):
    ky=ru=kk=en=uz=0.0;scripts=0;uz_unique=False
    for a,b,c,d,e,bits,unique in totals:
        ky+=a;ru+=b;kk+=c;en+=d;uz+=e;scripts|=bits;uz_unique=uz_unique or unique
    if not scripts:return "other",0.0
    if not scripts&1:ky=ru=kk=0
    elif not scripts&2:en=0
    scores=[ky,ru,kk,en,uz]
    # Kazakh-specific letters are strong evidence; common Kyrgyz/Kazakh
    # shared words must not overrule them.
    if KK_MARKER.search(text):
        scores[2]+=4
    if UZ_MARKER.search(text):scores[4]+=8
    # Uzbek apostrophes, including common typographic variants.
    if UZ_APOSTROPHE.search(text):scores[4]+=8
    if scripts&2 and uz_unique and UZ_LATIN.search(text):scores[4]+=1
    total=sum(scores)
    ky_score=round(scores[0]/total,3) if total else 0.0
    order=sorted(range(5),key=lambda i:scores[i],reverse=True)
    best,second=order[:2]
    if scores[best]<2.5 or scores[best]-scores[second]<1.0 or (total and scores[best]/total<.43):
        return "uncertain",None
    return ("ky","ru","kk","en","uz")[best],ky_score

@lru_cache(maxsize=16384)
def _fragment_total(text):
    return token_total(words(text))

def _language_quality(text,tokens=None):
    # Generic sentence-boundary cache: sum raw evidence, not predicted labels.
    # Token boundaries are unchanged, and marker bonuses are applied once.
    return classify_total(text,(_fragment_total(part) if len(part)<=512 else token_total(words(part))
                                for _,part in sentence_parts(text)))

@lru_cache(maxsize=8192)
def _cached_language(text):
    return _language_quality(text)

def language_quality(text):
    # Bound cached key sizes; large documents are not retained.
    return _cached_language(text) if len(text)<=512 else _language_quality(text)

# Kyrgyz vowel-harmony allomorphs. Latin brand pronunciation is often ambiguous;
# prefer preservation rather than guess the exact spoken harmony.
BRAND_SUFFIXES=frozenset(("да","де","до","дө","та","те","то","тө",
    "ды","ди","ду","дү","ты","ти","ту","тү","га","ге","го","гө","ка","ке","ко","кө",
    "дан","ден","дон","дөн","тан","тен","тон","төн","дын","дин","дун","дүн","тын","тин","тун","түн",
    "ны","ни","ну","нү","лар","лер","лор","лөр","дор","дөр","дар","дер","тар","тер","тор","төр"))
BRAND_RE=re.compile(r"[A-Za-z]{2,}([А-Яа-яЁёӨөҮүҢң]{1,4})")
def is_brand_suffix(token):
    m=BRAND_RE.fullmatch(token)
    return bool(m and m.group(1).casefold() in BRAND_SUFFIXES)

def _suggestion(token,offset,c):
    # Үй ("home") is an identifiable Kyrgyz lexical context, not a generic Y mapping.
    if c=="Y" and offset==0 and token.casefold()=="yй":return "Ү"
    return HOMOGLYPHS[c]

@lru_cache(maxsize=65536)
def token_homoglyph_flags(token):
    flags=[]
    if "Cyrillic" not in token_scripts(token) or is_brand_suffix(token):return ()
    for j,c in enumerate(token):
        if c in FOREIGN:
            flags.append({"kind":"ky_foreign_letter","start":j,"end":j+1,"codepoint":f"U+{ord(c):04X}","severity":"warning"})
        elif c in HOMOGLYPHS:
            flags.append({"kind":"ky_homoglyph","start":j,"end":j+1,"codepoint":f"U+{ord(c):04X}","suggestion":_suggestion(token,j,c),"severity":"warning"})
    return tuple(flags)

def homoglyph_flags(text):
    return [{**f,"start":f["start"]+m.start(),"end":f["end"]+m.start()}
            for m in WORD.finditer(text) for f in token_homoglyph_flags(m.group())]

def missing_special_flags(text,lang,tokens=None):
    if lang!="ky" or KY_MARKER.search(text):return []
    tokens=words(text) if tokens is None else tokens
    if not any(t in MISSING or t.startswith(("уйрон","жонунд")) for t in tokens):return []
    if sum(1 for t in tokens if sum(script(c)=="Cyrillic" for c in t)>=max(1,len(t)-1))>=4:
        return [{"kind":"ky_missing_special_letters","start":0,"end":len(text),"severity":"warning"}]
    return []

def quality_flags(text):
    lang,score=language_quality(text)
    return homoglyph_flags(text)+missing_special_flags(text,lang),lang,score

def repair_homoglyphs(text):
    chars=list(text);changes=[]
    for m in WORD.finditer(text):
        token=m.group()
        if not any(script(c)=="Cyrillic" for c in token) or is_brand_suffix(token):continue
        replacement=list(token);local=[]
        for j,c in enumerate(token):
            if c not in HOMOGLYPHS:continue
            suggestion=_suggestion(token,j,c)
            if c in AMBIGUOUS and not (c=="Y" and suggestion=="Ү"):continue
            replacement[j]=suggestion
            local.append({"start":m.start()+j,"end":m.start()+j+1,"before":c,"after":suggestion,"kind":"ky_homoglyph"})
        # Atomic per word: never apply a partial repair when Latin remains.
        if local and not any(script(c)=="Latin" for c in replacement):
            chars[m.start():m.end()]=replacement;changes.extend(local)
    return "".join(chars),changes
