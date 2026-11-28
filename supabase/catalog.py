"""FRIDGEWISE product catalogue: one source for supabase/seed.sql and the CATALOG block in index.html.

Run:  python3 supabase/catalog.py
Each row: name | search words (Uzbek, Russian, transliteration) | category | default location | typical size | brand | barcode
Barcodes are only included where they were confirmed on Open Food Facts product pages.
"""
import json, re, pathlib

D, M, F, B, DR, G, S, FR, C, MED, H = ('Dairy', 'Meat & fish', 'Fruit & vegetables', 'Bakery', 'Drinks', 'Grains & pasta',
                                     'Snacks & sweets', 'Frozen', 'Condiments & oils', 'Medicine', 'Household')
fr, fz, pa, me = 'fridge', 'freezer', 'pantry', 'medicine'

ROWS = [
 # ---- Dairy & eggs
 ('Milk 3.2%', 'sut moloko молоко', D, fr, '1 l'),
 ('Milk 2.5%', 'sut moloko молоко', D, fr, '1 l'),
 ('Lactose-free milk', 'sut moloko bezlaktoznoe безлактозное молоко', D, fr, '1 l'),
 ('Kefir', 'kefir кефир', D, fr, '1 l'),
 ('Qatiq (katyk)', 'qatiq katyk катык', D, fr, '500 ml'),
 ('Ayran', 'ayron ayran айран', D, fr, '1 l'),
 ('Plain yogurt', 'yogurt yogurt йогурт', D, fr, '400 g'),
 ('Fruit yogurt', 'yogurt mevali йогурт фруктовый', D, fr, '120 g'),
 ('Suzma', 'suzma сюзьма', D, fr, '500 g'),
 ('Cottage cheese (tvorog)', 'tvorog творог', D, fr, '400 g'),
 ('Sour cream (smetana)', 'smetana сметана', D, fr, '400 g'),
 ('Qaymoq (clotted cream)', 'qaymoq kaymak каймак', D, fr, '250 g'),
 ('Butter', 'sariyog saryog maslo сливочное масло', D, fr, '200 g'),
 ('Hard cheese', 'pishloq syr сыр', D, fr, '300 g'),
 ('Brynza (white cheese)', 'brinza brynza pishloq брынза', D, fr, '300 g'),
 ('Mozzarella', 'mozzarella pishloq моцарелла', D, fr, '125 g'),
 ('Processed cheese', 'plavlenniy pishloq плавленый сыр', D, fr, '90 g'),
 ('Cream', 'slivki qaymoq сливки', D, fr, '200 ml'),
 ('Condensed milk', 'sgushchenka quyultirilgan sut сгущенка сгущённое молоко', D, pa, '380 g'),
 ('Eggs', 'tuxum yaytsa яйца яйцо', D, fr, '10 pcs'),
 ('Quail eggs', 'bedana tuxumi perepelinye перепелиные яйца', D, fr, '20 pcs'),
 ('Qurt (dried yogurt balls)', 'qurt kurt курт', S, pa, '200 g'),
 # ---- Meat & fish
 ('Beef', 'mol gosht goshti govyadina говядина мясо', M, fr, '1 kg'),
 ('Lamb', 'qoy gosht goshti baranina баранина мясо', M, fr, '1 kg'),
 ('Minced meat', 'qiyma farsh фарш', M, fr, '500 g'),
 ('Whole chicken', 'tovuq kuritsa курица', M, fr, '1.5 kg'),
 ('Chicken breast', 'tovuq koʻkragi kurinaya grudka куриная грудка филе', M, fr, '1 kg'),
 ('Chicken legs', 'tovuq son okorochka окорочка', M, fr, '1 kg'),
 ('Chicken wings', 'tovuq qanot krylya крылья', M, fr, '1 kg'),
 ('Qazi (horse sausage)', 'qazi kazy казы', M, fr, '500 g'),
 ('Sausage (kolbasa)', 'kolbasa колбаса', M, fr, '400 g'),
 ('Frankfurters', 'sosiska sosiski сосиски', M, fr, '500 g'),
 ('Liver', 'jigar pechen печень', M, fr, '500 g'),
 ('Fish fillet', 'baliq ryba рыба филе', M, fr, '500 g'),
 ('Canned tuna', 'tunets baliq konserva тунец консервы', M, pa, '185 g'),
 # ---- Vegetables
 ('Potatoes', 'kartoshka kartofel картофель картошка', F, pa, '2 kg'),
 ('Onions', 'piyoz luk лук', F, pa, '1 kg'),
 ('Carrots', 'sabzi morkov морковь', F, fr, '1 kg'),
 ('Yellow carrots (for plov)', 'sariq sabzi morkov жёлтая морковь', F, fr, '1 kg'),
 ('Tomatoes', 'pomidor tomat помидоры томаты', F, fr, '1 kg'),
 ('Cucumbers', 'bodring ogurtsy огурцы', F, fr, '1 kg'),
 ('Bell peppers', 'bolgar qalampiri perets болгарский перец', F, fr, '500 g'),
 ('Chili peppers', 'achchiq qalampir ostriy perets острый перец', F, fr, '100 g'),
 ('Garlic', 'sarimsoq chesnok чеснок', F, pa, '3 heads'),
 ('Cabbage', 'karam kapusta капуста', F, fr, '1 head'),
 ('Eggplant', 'baqlajon baklazhan баклажан', F, fr, '1 kg'),
 ('Zucchini', 'qovoqcha kabachok кабачок', F, fr, '1 kg'),
 ('Pumpkin', 'qovoq tykva тыква', F, pa, '2 kg'),
 ('Radish', 'turp redis rediska редис редька', F, fr, '500 g'),
 ('Beetroot', 'lavlagi svekla свекла', F, fr, '1 kg'),
 ('Mushrooms', 'qoziqorin griby грибы шампиньоны', F, fr, '500 g'),
 ('Dill', 'shivit ukrop укроп', F, fr, '1 bunch'),
 ('Coriander leaves', 'kashnich kinza кинза', F, fr, '1 bunch'),
 ('Parsley', 'petrushka петрушка', F, fr, '1 bunch'),
 ('Green onions', 'kok piyoz zelyoniy luk зелёный лук', F, fr, '1 bunch'),
 ('Basil (rayhon)', 'rayhon bazilik базилик', F, fr, '1 bunch'),
 # ---- Fruit
 ('Lemons', 'limon лимон', F, fr, '500 g'),
 ('Apples', 'olma yabloki яблоки', F, fr, '1 kg'),
 ('Pears', 'nok grushi груши', F, fr, '1 kg'),
 ('Bananas', 'banan банан бананы', F, pa, '1 kg'),
 ('Oranges', 'apelsin апельсин', F, fr, '1 kg'),
 ('Mandarins', 'mandarin мандарин', F, fr, '1 kg'),
 ('Grapes', 'uzum vinograd виноград', F, fr, '1 kg'),
 ('Pomegranates', 'anor granat гранат', F, fr, '1 kg'),
 ('Melon', 'qovun dynya дыня', F, pa, '1 pcs'),
 ('Watermelon', 'tarvuz arbuz арбуз', F, pa, '1 pcs'),
 ('Apricots', 'orik abrikos абрикос', F, fr, '1 kg'),
 ('Peaches', 'shaftoli persik персики', F, fr, '1 kg'),
 ('Cherries', 'gilos chereshnya черешня', F, fr, '500 g'),
 ('Strawberries', 'qulupnay klubnika клубника', F, fr, '500 g'),
 ('Persimmons', 'xurmo khurma хурма', F, fr, '1 kg'),
 ('Figs', 'anjir inzhir инжир', F, fr, '500 g'),
 ('Quince', 'behi ayva айва', F, pa, '1 kg'),
 # ---- Dried fruit & nuts
 ('Raisins', 'mayiz izyum изюм', S, pa, '500 g'),
 ('Dried apricots', 'turshak qaysi kuraga курага', S, pa, '500 g'),
 ('Walnuts', 'yongoq gretskiy orekh грецкий орех', S, pa, '500 g'),
 ('Almonds', 'bodom mindal миндаль', S, pa, '250 g'),
 ('Pistachios', 'pista fistashki фисташки', S, pa, '200 g'),
 ('Peanuts', 'yeryongoq arakhis арахис', S, pa, '300 g'),
 ('Sunflower seeds', 'kungaboqar semechki семечки', S, pa, '200 g'),
 # ---- Bakery
 ('Non (Uzbek flatbread)', 'non lepyoshka лепёшка лепешка', B, pa, '1 pcs'),
 ('Patir', 'patir патыр', B, pa, '1 pcs'),
 ('Bread loaf', 'non khleb hleb хлеб батон', B, pa, '1 pcs'),
 ('Toast bread', 'tost tostoviy хлеб тостовый', B, pa, '500 g'),
 ('Lavash', 'lavash лаваш', B, pa, '1 pack'),
 ('Croissants', 'kruassan круассан', B, pa, '1 pack'),
 ('Somsa', 'somsa samsa самса', B, fr, '1 pcs'),
 ('Cake', 'tort торт', B, fr, '1 pcs'),
 # ---- Drinks
 ('Still water', 'suv voda вода', DR, pa, '1.5 l'),
 ('Sparkling mineral water', 'mineral suv gazirovannaya voda газированная минеральная вода', DR, pa, '1 l'),
 ('Orange juice', 'sharbat apelsin sok сок апельсиновый', DR, pa, '1 l'),
 ('Apple juice', 'olma sharbati sok сок яблочный', DR, pa, '1 l'),
 ('Compote', 'kompot компот', DR, fr, '1 l'),
 ('Green tea', 'kok choy zelyoniy chay зелёный чай', DR, pa, '100 g'),
 ('Black tea', 'qora choy chorniy chay чёрный чай', DR, pa, '100 g'),
 ('Tea bags', 'choy paketik chay чай пакетики', DR, pa, '25 pcs'),
 ('Instant coffee', 'qahva kofe кофе растворимый', DR, pa, '100 g'),
 ('Ground coffee', 'qahva kofe кофе молотый', DR, pa, '250 g'),
 ('Cocoa powder', 'kakao какао', DR, pa, '100 g'),
 ('Coca-Cola', 'kola cola кока-кола', DR, pa, '1.5 l', 'Coca-Cola'),
 ('Fanta', 'fanta фанта', DR, pa, '1.5 l', 'Coca-Cola'),
 ('Sprite', 'sprite спрайт', DR, pa, '1.5 l', 'Coca-Cola'),
 ('Pepsi', 'pepsi пепси', DR, pa, '1.5 l', 'PepsiCo'),
 ('Lactel Lyogkoye Utro lactose-free milk 3.2%', 'sut moloko безлактозное молоко лёгкое утро', D, fr, '1 l', 'Lactel'),
 # ---- Grains, pasta, legumes
 ('Rice (devzira)', 'guruch ris devzira рис девзира', G, pa, '1 kg'),
 ('Rice (lazer)', 'guruch ris lazer рис лазер', G, pa, '1 kg'),
 ('Long-grain rice', 'guruch ris рис', G, pa, '1 kg'),
 ('Buckwheat', 'grechka marjumak гречка', G, pa, '900 g'),
 ('Oat flakes', 'gerkules suli ovsyanka геркулес овсянка', G, pa, '500 g'),
 ('Semolina', 'manka manniy манка', G, pa, '500 g'),
 ('Mung beans', 'mosh mash маш', G, pa, '1 kg'),
 ('Chickpeas', 'noxat nut нут горох', G, pa, '1 kg'),
 ('Red beans', 'loviya fasol фасоль', G, pa, '1 kg'),
 ('Lentils', 'yasmiq chechevitsa чечевица', G, pa, '500 g'),
 ('Spaghetti', 'makaron spagetti спагетти макароны', G, pa, '400 g'),
 ('Penne pasta', 'makaron makarony макароны', G, pa, '400 g'),
 ('Vermicelli', 'vermishel вермишель', G, pa, '400 g'),
 ('Lagman noodles', 'lagmon lagman лагман лапша', G, pa, '500 g'),
 ('Instant noodles', 'lapsha bystrogo lapsha лапша быстрого приготовления', G, pa, '1 pack'),
 ('Wheat flour', 'un muka мука', G, pa, '2 kg'),
 ('Breakfast cereal', 'xlopya khlopya хлопья', G, pa, '300 g'),
 # ---- Oils, spices, sauces
 ('Sunflower oil', 'yog kungaboqar podsolnechnoe maslo подсолнечное масло', C, pa, '1 l'),
 ('Cottonseed oil', 'paxta yogi khlopkovoe maslo хлопковое масло', C, pa, '1 l'),
 ('Olive oil', 'zaytun yogi olivkovoe maslo оливковое масло', C, pa, '500 ml'),
 ('Salt', 'tuz sol соль', C, pa, '1 kg'),
 ('Sugar', 'shakar sakhar сахар', C, pa, '1 kg'),
 ('Cumin (zira)', 'zira kumin зира кумин', C, pa, '50 g'),
 ('Black pepper', 'qora murch chyorniy perets чёрный перец', C, pa, '50 g'),
 ('Ground red pepper', 'qizil qalampir krasniy perets красный перец', C, pa, '50 g'),
 ('Coriander seeds', 'kashnich urugi koriandr кориандр', C, pa, '50 g'),
 ('Bay leaves', 'lavr lavroviy list лавровый лист', C, pa, '10 g'),
 ('Tomato paste', 'tomat pastasi tomatnaya pasta томатная паста', C, pa, '500 g'),
 ('Ketchup', 'ketchup кетчуп', C, fr, '350 g'),
 ('Mayonnaise', 'mayonez майонез', C, fr, '400 g'),
 ('Mustard', 'gorchitsa xantal горчица', C, fr, '100 g'),
 ('Soy sauce', 'soya sousi soeviy sous соевый соус', C, pa, '250 ml'),
 ('Vinegar', 'sirka uksus уксус', C, pa, '500 ml'),
 ('Honey', 'asal myod мёд мед', C, pa, '500 g'),
 ('Jam', 'murabbo varenye dzhem варенье джем', C, pa, '400 g'),
 ('Baking powder', 'razryxlitel razrykhlitel разрыхлитель', C, pa, '10 g'),
 ('Dry yeast', 'xamirturush drozhzhi дрожжи', C, pa, '11 g'),
 # ---- Sweets & snacks
 ('Halva', 'holva khalva халва', S, pa, '300 g'),
 ('Navvot (crystal sugar)', 'navvot наввот', S, pa, '200 g'),
 ('Parvarda', 'parvarda парварда', S, pa, '300 g'),
 ('Chocolate bar', 'shokolad шоколад', S, pa, '90 g'),
 ('Candies', 'konfet konfety конфеты', S, pa, '500 g'),
 ('Cookies', 'pechenye печенье', S, pa, '300 g'),
 ('Wafers', 'vafli вафли', S, pa, '200 g'),
 ('Crisps', 'chips chipsy чипсы', S, pa, '100 g'),
 ('Rusks', 'suxari suxarik sukhari сухари сухарики', S, pa, '200 g'),
 # ---- Frozen
 ('Chuchvara (dumplings)', 'chuchvara pelmeni пельмени чучвара', FR, fz, '1 kg'),
 ('Manti', 'manti manty манты', FR, fz, '1 kg'),
 ('Frozen vegetables', 'muzlatilgan sabzavot zamorozhennye ovoshchi замороженные овощи', FR, fz, '400 g'),
 ('Frozen berries', 'muzlatilgan rezavor yagody замороженные ягоды', FR, fz, '300 g'),
 ('Frozen fish', 'baliq zamorozhennaya ryba замороженная рыба', FR, fz, '1 kg'),
 ('Ice cream', 'muzqaymoq morozhenoe мороженое', FR, fz, '500 g'),
 # ---- Household
 ('Dish soap', 'idish yuvish sredstvo dlya posudy средство для посуды', H, pa, '500 ml'),
 ('Laundry detergent', 'kir yuvish poroshok стиральный порошок', H, pa, '3 kg'),
 ('Toilet paper', 'hojatxona qogozi tualetnaya bumaga туалетная бумага', H, pa, '8 rolls'),
 ('Paper towels', 'qogoz sochiq bumazhnye polotentsa бумажные полотенца', H, pa, '2 rolls'),
 ('Napkins', 'salfetka salfetki салфетки', H, pa, '100 pcs'),
 ('Trash bags', 'chiqindi paketi musornye pakety мусорные пакеты', H, pa, '30 pcs'),
 ('Hand soap', 'sovun mylo мыло', H, pa, '1 pcs'),
 ('Shampoo', 'shampun шампунь', H, pa, '400 ml'),
 ('Toothpaste', 'tish pastasi zubnaya pasta зубная паста', H, pa, '100 ml'),
 ('Sponges', 'gubka gubki губки', H, pa, '5 pcs'),
 ('Aluminium foil', 'folga folga фольга', H, pa, '10 m'),
 ('Cling film', 'plyonka plenka пищевая плёнка', H, pa, '20 m'),
 # ---- Medicines (recording only; the app never recommends medicines)
 ('Paracetamol tablets', 'paratsetamol парацетамол', MED, me, '10 tablets'),
 ('Ibuprofen tablets', 'ibuprofen ибупрофен', MED, me, '10 tablets'),
 ('Activated charcoal', 'aktivlashtirilgan komir aktivirovanniy ugol активированный уголь', MED, me, '10 tablets'),
 ('Adhesive plasters', 'plastir plastyr пластырь', MED, me, '20 pcs'),
 ('Bandage', 'bint бинт', MED, me, '1 pcs'),
 ('Iodine solution', 'yod iod йод', MED, me, '25 ml'),
 ('Hydrogen peroxide', 'vodorod peroksidi perekis перекись водорода', MED, me, '100 ml'),
 ('Brilliant green (zelyonka)', 'zelyonka zelenka зелёнка', MED, me, '10 ml'),
 ('Oral rehydration salts', 'regidron регидрон', MED, me, '10 sachets'),
]

# Confirmed on Open Food Facts product pages (country: Uzbekistan). Scanning also pulls
# any extra details (photo, ingredients, nutrition) from Open Food Facts.
BARCODED = [
 ('Coca-Cola', 'kola cola кока-кола', DR, pa, '0.5 l', 'Coca-Cola', '4780069000680'),
 ('Hydrolife Eco sparkling mineral water', 'suv mineral voda вода минеральная', DR, pa, '1 l', 'Hydrolife', '4780012960177'),
 ('PureMilky', 'sut moloko молоко', D, fr, '350', 'Sahovat', '4780080130748'),
 ('Engil', 'sut moloko молоко musaffo', D, fr, '', 'Milk House', '4780047222547'),
 ('Gerkules oat flakes', 'gerkules suli ovsyanka геркулес', G, pa, '', '', '4780094930426'),
 ('Bruni Krember', 'shokolad konfet печенье', S, pa, '19 g', '', '0478003391540'),
 ('Zarqand sweets', 'zarqand shirinlik konfet конфеты', S, pa, '', 'Zarqand', '4780028313110'),
 ('Mustard (gorchitsa)', 'gorchitsa xantal горчица', C, fr, '', '', '4780016790664'),
 ('Suxarik (rusks)', 'suxarik suxari сухарики', S, pa, '', '', '4780078150116'),
 ('Baby porridge (kasha)', 'kasha bolalar bo\'tqa каша детская', G, pa, '', 'Nestlé', '4600680023489'),
]


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def build():
    out, seen = [], set()
    for r in ROWS:
        name, al, cat, loc, size, *rest = r
        brand = rest[0] if rest else ''
        i = 'cat-' + slug(name)
        assert i not in seen, i
        seen.add(i)
        out.append([i, name, al, cat, loc, size, brand, '', *NAMES[name]])
    for name, al, cat, loc, size, brand, gtin in BARCODED:
        i = 'cat-' + gtin
        assert i not in seen, i
        seen.add(i)
        out.append([i, name, al, cat, loc, size, brand, gtin, *NAMES[name]])
    return out




# Display names in Uzbek and Russian (English name → (oʻzbekcha, русский)).
NAMES = {
 'Milk 3.2%': ('Sut 3,2%', 'Молоко 3,2%'), 'Milk 2.5%': ('Sut 2,5%', 'Молоко 2,5%'), 'Lactose-free milk': ('Laktozasiz sut', 'Безлактозное молоко'),
 'Kefir': ('Kefir', 'Кефир'), 'Qatiq (katyk)': ('Qatiq', 'Катык'), 'Ayran': ('Ayron', 'Айран'), 'Plain yogurt': ('Yogurt', 'Йогурт натуральный'),
 'Fruit yogurt': ('Mevali yogurt', 'Йогурт фруктовый'), 'Suzma': ('Suzma', 'Сюзьма'), 'Cottage cheese (tvorog)': ('Tvorog', 'Творог'),
 'Sour cream (smetana)': ('Smetana', 'Сметана'), 'Qaymoq (clotted cream)': ('Qaymoq', 'Каймак'), 'Butter': ('Sariyogʻ', 'Сливочное масло'),
 'Hard cheese': ('Qattiq pishloq', 'Твёрдый сыр'), 'Brynza (white cheese)': ('Brinza', 'Брынза'), 'Mozzarella': ('Motsarella', 'Моцарелла'),
 'Processed cheese': ('Eritilgan pishloq', 'Плавленый сыр'), 'Cream': ('Qaymoq (slivki)', 'Сливки'), 'Condensed milk': ('Quyultirilgan sut', 'Сгущённое молоко'),
 'Eggs': ('Tuxum', 'Яйца'), 'Quail eggs': ('Bedana tuxumi', 'Перепелиные яйца'), 'Qurt (dried yogurt balls)': ('Qurt', 'Курт'),
 'Beef': ('Mol goʻshti', 'Говядина'), 'Lamb': ('Qoʻy goʻshti', 'Баранина'), 'Minced meat': ('Qiyma', 'Фарш'), 'Whole chicken': ('Butun tovuq', 'Курица целая'),
 'Chicken breast': ('Tovuq koʻkragi', 'Куриная грудка'), 'Chicken legs': ('Tovuq soni', 'Куриные окорочка'), 'Chicken wings': ('Tovuq qanoti', 'Куриные крылья'),
 'Qazi (horse sausage)': ('Qazi', 'Казы'), 'Sausage (kolbasa)': ('Kolbasa', 'Колбаса'), 'Frankfurters': ('Sosiska', 'Сосиски'), 'Liver': ('Jigar', 'Печень'),
 'Fish fillet': ('Baliq filesi', 'Рыбное филе'), 'Canned tuna': ('Tunets konservasi', 'Тунец консервированный'),
 'Potatoes': ('Kartoshka', 'Картофель'), 'Onions': ('Piyoz', 'Лук'), 'Carrots': ('Sabzi', 'Морковь'), 'Yellow carrots (for plov)': ('Sariq sabzi (palov uchun)', 'Жёлтая морковь (для плова)'),
 'Tomatoes': ('Pomidor', 'Помидоры'), 'Cucumbers': ('Bodring', 'Огурцы'), 'Bell peppers': ('Bolgar qalampiri', 'Болгарский перец'), 'Chili peppers': ('Achchiq qalampir', 'Острый перец'),
 'Garlic': ('Sarimsoq', 'Чеснок'), 'Cabbage': ('Karam', 'Капуста'), 'Eggplant': ('Baqlajon', 'Баклажан'), 'Zucchini': ('Qovoqcha', 'Кабачок'), 'Pumpkin': ('Qovoq', 'Тыква'),
 'Radish': ('Turp', 'Редис'), 'Beetroot': ('Lavlagi', 'Свёкла'), 'Mushrooms': ('Qoʻziqorin', 'Грибы'), 'Dill': ('Shivit', 'Укроп'), 'Coriander leaves': ('Kashnich', 'Кинза'),
 'Parsley': ('Petrushka', 'Петрушка'), 'Green onions': ('Koʻk piyoz', 'Зелёный лук'), 'Basil (rayhon)': ('Rayhon', 'Базилик'),
 'Lemons': ('Limon', 'Лимоны'), 'Apples': ('Olma', 'Яблоки'), 'Pears': ('Nok', 'Груши'), 'Bananas': ('Banan', 'Бананы'), 'Oranges': ('Apelsin', 'Апельсины'),
 'Mandarins': ('Mandarin', 'Мандарины'), 'Grapes': ('Uzum', 'Виноград'), 'Pomegranates': ('Anor', 'Гранаты'), 'Melon': ('Qovun', 'Дыня'), 'Watermelon': ('Tarvuz', 'Арбуз'),
 'Apricots': ('Oʻrik', 'Абрикосы'), 'Peaches': ('Shaftoli', 'Персики'), 'Cherries': ('Gilos', 'Черешня'), 'Strawberries': ('Qulupnay', 'Клубника'), 'Persimmons': ('Xurmo', 'Хурма'),
 'Figs': ('Anjir', 'Инжир'), 'Quince': ('Behi', 'Айва'),
 'Raisins': ('Mayiz', 'Изюм'), 'Dried apricots': ('Turshak', 'Курага'), 'Walnuts': ('Yongʻoq', 'Грецкие орехи'), 'Almonds': ('Bodom', 'Миндаль'), 'Pistachios': ('Pista', 'Фисташки'),
 'Peanuts': ('Yeryongʻoq', 'Арахис'), 'Sunflower seeds': ('Kungaboqar pistasi', 'Семечки'),
 'Non (Uzbek flatbread)': ('Non', 'Лепёшка'), 'Patir': ('Patir', 'Патыр'), 'Bread loaf': ('Buxanka non', 'Хлеб'), 'Toast bread': ('Tost noni', 'Тостовый хлеб'),
 'Lavash': ('Lavash', 'Лаваш'), 'Croissants': ('Kruassan', 'Круассаны'), 'Somsa': ('Somsa', 'Самса'), 'Cake': ('Tort', 'Торт'),
 'Still water': ('Gazsiz suv', 'Вода без газа'), 'Sparkling mineral water': ('Gazli mineral suv', 'Минеральная вода с газом'), 'Orange juice': ('Apelsin sharbati', 'Апельсиновый сок'),
 'Apple juice': ('Olma sharbati', 'Яблочный сок'), 'Compote': ('Kompot', 'Компот'), 'Green tea': ('Koʻk choy', 'Зелёный чай'), 'Black tea': ('Qora choy', 'Чёрный чай'),
 'Tea bags': ('Paketli choy', 'Чай в пакетиках'), 'Instant coffee': ('Eriydigan qahva', 'Растворимый кофе'), 'Ground coffee': ('Maydalangan qahva', 'Молотый кофе'),
 'Cocoa powder': ('Kakao', 'Какао'), 'Coca-Cola': ('Coca-Cola', 'Coca-Cola'), 'Fanta': ('Fanta', 'Fanta'), 'Sprite': ('Sprite', 'Sprite'), 'Pepsi': ('Pepsi', 'Pepsi'),
 'Lactel Lyogkoye Utro lactose-free milk 3.2%': ('Lactel «Lyogkoye utro» laktozasiz sut 3,2%', 'Lactel «Лёгкое утро» безлактозное 3,2%'),
 'Rice (devzira)': ('Guruch (devzira)', 'Рис девзира'), 'Rice (lazer)': ('Guruch (lazer)', 'Рис лазер'), 'Long-grain rice': ('Uzun donli guruch', 'Рис длиннозёрный'),
 'Buckwheat': ('Grechka', 'Гречка'), 'Oat flakes': ('Suli yormasi', 'Овсяные хлопья'), 'Semolina': ('Manka', 'Манка'), 'Mung beans': ('Mosh', 'Маш'),
 'Chickpeas': ('Noʻxat', 'Нут'), 'Red beans': ('Loviya', 'Фасоль'), 'Lentils': ('Yasmiq', 'Чечевица'), 'Spaghetti': ('Spagetti', 'Спагетти'), 'Penne pasta': ('Makaron (penne)', 'Макароны пенне'),
 'Vermicelli': ('Vermishel', 'Вермишель'), 'Lagman noodles': ('Lagʻmon ugrasi', 'Лапша для лагмана'), 'Instant noodles': ('Tez tayyorlanadigan ugra', 'Лапша быстрого приготовления'),
 'Wheat flour': ('Bugʻdoy uni', 'Пшеничная мука'), 'Breakfast cereal': ('Nonushta yormasi', 'Хлопья для завтрака'),
 'Sunflower oil': ('Kungaboqar yogʻi', 'Подсолнечное масло'), 'Cottonseed oil': ('Paxta yogʻi', 'Хлопковое масло'), 'Olive oil': ('Zaytun yogʻi', 'Оливковое масло'),
 'Salt': ('Tuz', 'Соль'), 'Sugar': ('Shakar', 'Сахар'), 'Cumin (zira)': ('Zira', 'Зира'), 'Black pepper': ('Qora murch', 'Чёрный перец'), 'Ground red pepper': ('Qizil qalampir', 'Красный молотый перец'),
 'Coriander seeds': ('Kashnich urugʻi', 'Кориандр'), 'Bay leaves': ('Lavr bargi', 'Лавровый лист'), 'Tomato paste': ('Tomat pastasi', 'Томатная паста'), 'Ketchup': ('Ketchup', 'Кетчуп'),
 'Mayonnaise': ('Mayonez', 'Майонез'), 'Mustard': ('Xantal', 'Горчица'), 'Soy sauce': ('Soya sousi', 'Соевый соус'), 'Vinegar': ('Sirka', 'Уксус'), 'Honey': ('Asal', 'Мёд'),
 'Jam': ('Murabbo', 'Варенье'), 'Baking powder': ('Xamir koʻpchitkich', 'Разрыхлитель'), 'Dry yeast': ('Quruq xamirturush', 'Сухие дрожжи'),
 'Halva': ('Holva', 'Халва'), 'Navvot (crystal sugar)': ('Navvot', 'Наввот'), 'Parvarda': ('Parvarda', 'Парварда'), 'Chocolate bar': ('Shokolad', 'Шоколад'),
 'Candies': ('Konfet', 'Конфеты'), 'Cookies': ('Pechenye', 'Печенье'), 'Wafers': ('Vafli', 'Вафли'), 'Crisps': ('Chips', 'Чипсы'), 'Rusks': ('Suxari', 'Сухари'),
 'Chuchvara (dumplings)': ('Chuchvara', 'Чучвара (пельмени)'), 'Manti': ('Manti', 'Манты'), 'Frozen vegetables': ('Muzlatilgan sabzavotlar', 'Замороженные овощи'),
 'Frozen berries': ('Muzlatilgan rezavorlar', 'Замороженные ягоды'), 'Frozen fish': ('Muzlatilgan baliq', 'Замороженная рыба'), 'Ice cream': ('Muzqaymoq', 'Мороженое'),
 'Dish soap': ('Idish yuvish vositasi', 'Средство для посуды'), 'Laundry detergent': ('Kir yuvish kukuni', 'Стиральный порошок'), 'Toilet paper': ('Hojatxona qogʻozi', 'Туалетная бумага'),
 'Paper towels': ('Qogʻoz sochiq', 'Бумажные полотенца'), 'Napkins': ('Salfetka', 'Салфетки'), 'Trash bags': ('Chiqindi paketlari', 'Мусорные пакеты'), 'Hand soap': ('Sovun', 'Мыло'),
 'Shampoo': ('Shampun', 'Шампунь'), 'Toothpaste': ('Tish pastasi', 'Зубная паста'), 'Sponges': ('Gubka', 'Губки'), 'Aluminium foil': ('Folga', 'Фольга'), 'Cling film': ('Oziq-ovqat plyonkasi', 'Пищевая плёнка'),
 'Paracetamol tablets': ('Paratsetamol tabletkalari', 'Парацетамол, таблетки'), 'Ibuprofen tablets': ('Ibuprofen tabletkalari', 'Ибупрофен, таблетки'),
 'Activated charcoal': ('Faollashtirilgan koʻmir', 'Активированный уголь'), 'Adhesive plasters': ('Plastir', 'Пластырь'), 'Bandage': ('Bint', 'Бинт'), 'Iodine solution': ('Yod eritmasi', 'Раствор йода'),
 'Hydrogen peroxide': ('Vodorod peroksidi', 'Перекись водорода'), 'Brilliant green (zelyonka)': ('Zelyonka', 'Зелёнка'), 'Oral rehydration salts': ('Regidratatsiya tuzlari', 'Соли для регидратации'),
 'Hydrolife Eco sparkling mineral water': ('Hydrolife Eco gazli mineral suv', 'Hydrolife Eco минеральная вода с газом'), 'PureMilky': ('PureMilky', 'PureMilky'), 'Engil': ('Engil', 'Engil'),
 'Gerkules oat flakes': ('Gerkules suli yormasi', 'Геркулес'), 'Bruni Krember': ('Bruni Krember', 'Bruni Krember'), 'Zarqand sweets': ('Zarqand shirinliklari', 'Сладости Zarqand'),
 'Mustard (gorchitsa)': ('Xantal', 'Горчица'), 'Suxarik (rusks)': ('Suxarik', 'Сухарики'), 'Baby porridge (kasha)': ('Bolalar boʻtqasi', 'Детская каша'),
}


if __name__ == '__main__':
    root = pathlib.Path(__file__).resolve().parent.parent
    cat = build()
    # seed.sql
    lines = ['-- FRIDGEWISE starter catalogue (%d products). Generated by supabase/catalog.py.' % len(cat),
             '-- Run in Supabase → SQL Editor after schema.sql. Safe to run again.',
             'insert into public.products (id, gtin, d) values']
    vals = []
    for i, name, al, c, loc, size, brand, gtin, uz, ru in cat:
        d = {'name': name, 'name_uz': uz, 'name_ru': ru, 'brand': brand, 'cat': c, 'size': size, 'aliases': al + ' ' + uz.lower() + ' ' + ru.lower(), 'dloc': loc,
             'src': 'FRIDGEWISE catalogue', 'at': 0}
        g = "'%s'" % gtin if gtin else 'null'
        vals.append("  ('%s', %s, $j$%s$j$::jsonb)" % (i, g, json.dumps(d, ensure_ascii=False)))
    lines.append(',\n'.join(vals))
    lines.append('on conflict (id) do update set gtin = excluded.gtin, d = public.products.d || excluded.d;')
    (root / 'supabase' / 'seed.sql').write_text('\n'.join(lines) + '\n')
    # index.html CATALOG block
    p = root / 'index.html'
    html = p.read_text()
    block = 'const CATALOG=' + json.dumps(cat, ensure_ascii=False, separators=(',', ':')) + ';'
    html, n = re.subn(r'const CATALOG=\[.*?\];', lambda m: block, html, flags=re.S)
    assert n == 1, 'CATALOG marker not found in index.html'
    p.write_text(html)
    print(len(cat), 'products written')

