# Tiny Brains autocorrect: fixes common spelling mistakes in a user's question before it is
# matched against the knowledge base, theory topics and code synthesizer.
#
# Design (India-first and conservative, so a correct word is never "fixed" into a wrong one):
# - Protected words are never changed: every country, Indian states, union territories and major
#   cities, well-known Indian personalities, and Indian schemes, institutions and acronyms.
# - Untouched spans: URLs and web addresses, e-mail addresses, `code`, "quoted text", and
#   programming identifiers (snake_case, camelCase, file.py, dotted.names, hyphenated-words).
# - Maths, calculator and unit-conversion questions keep their expression exactly as typed; only a
#   misspelled command word ("caluclate") is fixed, from the curated list below.
# - Two kinds of correction:
#     1. A curated list of known typos (English, CS/tech and Indian terms): always applied.
#     2. A fuzzy fix for an unknown word: only when exactly one clean vocabulary word is one edit
#        away (two for long words), starts with the same letter (or the first two letters are
#        swapped), and most of the question is made of known words. Gibberish is left alone.
# - The capitalisation pattern of each word is preserved ("Pythn" -> "Python").
#
# The module has no dependency on the rest of src, so the engine, tests and scripts can all use it.
import re
from collections import Counter
from typing import Dict, Iterable, Mapping, Optional, Tuple, Union

try:  # rapidfuzz is optional; a small pure-Python fallback is used without it
    from rapidfuzz import process as _rf_process
    from rapidfuzz.distance import OSA as _OSA

    def _distance(a: str, b: str) -> int:
        return _OSA.distance(a, b)
except Exception:  # pragma: no cover - exercised only without rapidfuzz
    _rf_process = None

    def _distance(a: str, b: str) -> int:
        """Optimal string alignment distance (Levenshtein plus adjacent transpositions)."""
        la, lb = len(a), len(b)
        d = [[0] * (lb + 1) for _ in range(la + 1)]
        for i in range(la + 1):
            d[i][0] = i
        for j in range(lb + 1):
            d[0][j] = j
        for i in range(1, la + 1):
            for j in range(1, lb + 1):
                cost = 0 if a[i - 1] == b[j - 1] else 1
                d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + cost)
                if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                    d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
        return d[la][lb]


# ---------------------------------------------------------------- protected proper nouns

COUNTRIES = """
afghanistan albania algeria andorra angola antigua barbuda argentina armenia australia austria azerbaijan
bahamas bahrain bangladesh barbados belarus belgium belize benin bhutan bolivia bosnia herzegovina botswana
brazil brunei bulgaria burkina faso burundi cabo verde cambodia cameroon canada central african republic chad
chile china colombia comoros congo costa rica croatia cuba cyprus czechia czech denmark djibouti dominica
dominican ecuador egypt el salvador equatorial guinea eritrea estonia eswatini swaziland ethiopia fiji finland
france gabon gambia georgia germany ghana greece grenada guatemala bissau guyana haiti honduras hungary iceland
india indonesia iran iraq ireland israel italy ivory jamaica japan jordan kazakhstan kenya kiribati korea kosovo
kuwait kyrgyzstan laos latvia lebanon lesotho liberia libya liechtenstein lithuania luxembourg madagascar malawi
malaysia maldives mali malta marshall mauritania mauritius mexico micronesia moldova monaco mongolia montenegro
morocco mozambique myanmar burma namibia nauru nepal netherlands holland zealand nicaragua niger nigeria
macedonia norway oman pakistan palau palestine panama papua paraguay peru philippines poland portugal qatar
romania russia rwanda kitts nevis lucia vincent grenadines samoa marino sao tome principe saudi arabia senegal
serbia seychelles sierra leone singapore slovakia slovenia solomon somalia sudan spain sri lanka suriname sweden
switzerland syria taiwan tajikistan tanzania thailand timor leste togo tonga trinidad tobago tunisia turkey
turkiye turkmenistan tuvalu uganda ukraine emirates kingdom britain england scotland wales usa america uruguay
uzbekistan vanuatu vatican venezuela vietnam yemen zambia zimbabwe
""".split()

INDIAN_PLACES = """
andhra pradesh arunachal assam bihar chhattisgarh goa gujarat haryana himachal jharkhand karnataka kerala madhya
maharashtra manipur meghalaya mizoram nagaland odisha orissa punjab rajasthan sikkim tamil nadu telangana tripura
uttar uttarakhand uttaranchal bengal andaman nicobar chandigarh dadra nagar haveli daman diu delhi jammu kashmir
ladakh lakshadweep puducherry pondicherry bharat hindustan
mumbai bombay kolkata calcutta chennai madras bengaluru bangalore hyderabad secunderabad ahmedabad pune surat
jaipur lucknow kanpur nagpur indore thane bhopal visakhapatnam vizag patna vadodara baroda ghaziabad ludhiana
agra nashik faridabad meerut rajkot varanasi banaras kashi srinagar aurangabad dhanbad amritsar allahabad
prayagraj ranchi howrah coimbatore jabalpur gwalior vijayawada jodhpur madurai raipur kota guwahati solapur
hubli dharwad mysuru mysore tiruchirappalli trichy bareilly aligarh moradabad gurugram gurgaon noida jalandhar
bhubaneswar cuttack puri rourkela sambalpur berhampur salem warangal guntur bhiwandi saharanpur gorakhpur bikaner
amravati jamshedpur bhilai kochi cochin thiruvananthapuram trivandrum kozhikode calicut thrissur dehradun
haridwar rishikesh shimla manali udaipur ajmer pushkar mangaluru mangalore belagavi belgaum kolhapur imphal
shillong aizawl kohima agartala itanagar gangtok dispur panaji margao silvassa kavaratti leh kargil jammu
port blair darjeeling siliguri asansol durgapur ujjain tirupati nellore kakinada rajahmundry vellore
tirunelveli thanjavur kanyakumari ooty madikeri hampi bodh gaya nalanda vaishali
ganga ganges yamuna brahmaputra godavari krishna kaveri cauvery narmada tapti mahanadi sutlej beas chenab
jhelum ravi indus himalaya himalayas aravalli vindhya satpura sahyadri nilgiri
""".split()

INDIAN_PEOPLE = """
mahatma gandhi mohandas karamchand gandhiji bapu jawaharlal nehru indira rajiv sonia rahul priyanka sardar
vallabhbhai patel bhimrao ambedkar babasaheb subhas subhash chandra bose netaji bhagat singh sukhdev rajguru
chandrashekhar azad rabindranath tagore swami vivekananda ramakrishna paramahamsa raja ram mohan roy ishwar
vidyasagar jyotirao savitribai phule bal gangadhar tilak gopal krishna gokhale lala lajpat rai bipin pal
dadabhai naoroji sarojini naidu annie besant maulana abul kalam apj abdul kalam avul pakir jainulabdeen
chandrasekhara venkata raman ramanujan srinivasa aryabhata aryabhatta bhaskara brahmagupta varahamihira
chanakya kautilya ashoka chandragupta maurya akbar babur humayun aurangzeb shivaji maharaj rana pratap
lakshmibai rani jhansi tipu sultan ranjit prithviraj chauhan harshavardhana kalidasa tulsidas kabir mirabai
guru nanak gobind homi bhabha vikram sarabhai satish dhawan meghnad saha jagadish bose har gobind khorana
amartya sen kailash satyarthi mother teresa narendra damodardas modi droupadi murmu ram nath kovind pranab
mukherjee pratibha patil manmohan atal bihari vajpayee lal bahadur shastri morarji desai deve gowda inder kumar
gujral chandra shekhar narasimha rao charan zail venkaiah jagdeep dhankhar radhakrishnan rajendra prasad zakir
husain giri sanjiva reddy amit shah rajnath nirmala sitharaman jaishankar piyush goyal nitin gadkari naveen
patnaik biju mohan majhi yogi adityanath mamata banerjee arvind kejriwal nitish stalin pinarayi vijayan siddaramaiah
revanth chandrababu jagan mohan uddhav thackeray devendra fadnavis eknath shinde bhupendra hemant soren himanta
biswa sarma omar abdullah mehbooba mufti sharad pawar lalu prasad yadav akhilesh mayawati
virat kohli sachin tendulkar mahendra dhoni rohit sharma kapil dev sunil gavaskar jasprit bumrah hardik pandya
ravindra jadeja smriti mandhana mithali raj anil kumble rahul dravid sourav ganguly yuvraj neeraj chopra pv sindhu
saina nehwal mary kom milkha abhinav bindra sania mirza viswanathan anand dhyan chand leander paes
amitabh bachchan shah rukh khan salman aamir lata mangeshkar asha bhosle ar rahman kishore satyajit ray
ratan tata mukesh ambani gautam adani narayana murthy azim premji sundar pichai satya nadella
kumar singh sharma verma gupta mishra tiwari pandey dubey yadav reddy rao naidu nair menon iyer iyengar pillai
das dutta ghosh chatterjee banerjee mukherjee bhattacharya sen roy bose khan ahmed hussain ali patel shah mehta
desai joshi kulkarni deshpande jain agarwal bansal chopra kapoor malhotra khanna arora sethi bhatia gill sandhu
""".split()

INDIAN_TERMS = """
aadhaar digilocker umang cpgrams pgportal uidai isro drdo barc csir icmr icar aiims iit iits iim iims nit nits
iiit iisc rbi sebi irdai pfrda nabard sidbi npci upi bhim imps neft rtgs nach aeps rupay gst gstn cbdt cbic
pan tan itr tds tcs epfo esic nps ppf ssy apy pmjdy pmjjby pmsby pmay mgnrega mgnregs nrega ayushman pmjay
abha jan dhan aushadhi ujjwala swachh bharat mission yojana yojna pradhan mantri sukanya samriddhi atal
mudra udyam msme dpiit startup niti aayog upsc ssc ibps sbi cbse icse ncert nios nta jee neet cuet gate cat
clat nda cds afcat ugc aicte nmc dci bci icai icsi icmai bns bnss bsa ipc crpc cpc rti dpdp copra pocso
ndps uapa afspa nhrc ncw ncsc ncpcr cvc cbi nia ed eci cag niti lok sabha rajya vidhan parishad panchayat
gram nagar nigam palika zila tehsil taluka mandal sarpanch mukhiya lokpal lokayukta doordarshan prasar akashvani
irctc ntpc ongc bhel sail gail iocl bpcl hpcl lic hal bel coal nhai rail vande sanchar saathi cert in
kendriya vidyalaya navodaya rupee rupees paise lakh lakhs crore crores
chandrayaan mangalyaan gaganyaan aditya pslv gslv lvm agni prithvi brahmos tejas akash
diwali deepavali holi eid christmas pongal onam bihu durga puja navratri dussehra ganesh chaturthi raksha bandhan
lohri baisakhi vaisakhi makar sankranti janmashtami ugadi gudi padwa chhath karva chauth
hindi bengali telugu marathi tamil urdu gujarati kannada odia malayalam punjabi assamese maithili sanskrit
konkani manipuri nepali bodo dogri santali sindhi kashmiri
""".split()

PROTECTED_WORDS = frozenset(w.lower() for w in COUNTRIES + INDIAN_PLACES + INDIAN_PEOPLE + INDIAN_TERMS)


# ---------------------------------------------------------------- curated typo list

COMMON_TYPOS: Dict[str, str] = {
    # everyday English
    "teh": "the", "hte": "the", "waht": "what", "whta": "what", "wht": "what", "hwo": "how", "wich": "which",
    "whcih": "which", "becuase": "because", "beacuse": "because", "becasue": "because", "untill": "until",
    "recieve": "receive", "recieved": "received", "seperate": "separate", "seperately": "separately",
    "definately": "definitely", "definatly": "definitely", "occured": "occurred", "occurence": "occurrence",
    "thier": "their", "freind": "friend", "beleive": "believe", "acheive": "achieve", "adress": "address",
    "begining": "beginning", "comming": "coming", "completly": "completely", "concious": "conscious",
    "existance": "existence", "foriegn": "foreign", "happend": "happened", "immediatly": "immediately",
    "independant": "independent", "knowlege": "knowledge", "knowldge": "knowledge", "libary": "library",
    "neccessary": "necessary", "necesary": "necessary", "neccesary": "necessary", "occassion": "occasion",
    "posession": "possession", "prefered": "preferred", "publically": "publicly", "realy": "really",
    "refered": "referred", "relevent": "relevant", "religous": "religious", "remeber": "remember",
    "sentance": "sentence", "succesful": "successful", "successfull": "successful", "sucess": "success",
    "suprise": "surprise", "tommorow": "tomorrow", "tommorrow": "tomorrow", "truely": "truly", "wierd": "weird",
    "writting": "writing", "grammer": "grammar", "langauge": "language", "languge": "language",
    "explian": "explain", "expalin": "explain", "exlpain": "explain", "explane": "explain", "explin": "explain",
    "examle": "example", "exmaple": "example", "exapmle": "example", "questoin": "question",
    "quesiton": "question", "qustion": "question", "anwser": "answer", "answr": "answer",
    "diffrence": "difference", "differnce": "difference", "diference": "difference", "diffrent": "different",
    "differnt": "different", "beween": "between", "betwen": "between", "bewteen": "between",
    "advantges": "advantages", "advantags": "advantages", "disadvantges": "disadvantages",
    "importnt": "important", "importent": "important", "imporant": "important", "infomation": "information",
    "informaton": "information", "enviroment": "environment", "enviornment": "environment",
    "managment": "management", "developement": "development", "devlopment": "development",
    "defination": "definition", "definiton": "definition", "descibe": "describe", "discribe": "describe",
    "calcualte": "calculate", "caluclate": "calculate", "calculte": "calculate", "claculate": "calculate",
    "calulate": "calculate", "calcuate": "calculate", "solv": "solve",
    # CS and technology
    "pythn": "python", "pyhton": "python", "pythno": "python", "phyton": "python", "pyton": "python",
    "javscript": "javascript", "javascrpt": "javascript", "javasript": "javascript", "javascipt": "javascript",
    "jvascript": "javascript", "typscript": "typescript", "typescrpt": "typescript",
    "algoritm": "algorithm", "algorithim": "algorithm", "algrithm": "algorithm", "alogrithm": "algorithm",
    "algorthm": "algorithm", "algoritms": "algorithms", "algorithims": "algorithms",
    "recurssion": "recursion", "recusion": "recursion", "recurison": "recursion",
    "fucntion": "function", "funtion": "function", "fuction": "function", "functon": "function",
    "varible": "variable", "vairable": "variable", "lenght": "length", "widht": "width", "heigth": "height",
    "databse": "database", "datbase": "database", "databsae": "database", "sturcture": "structure",
    "structre": "structure", "strucutre": "structure", "programing": "programming", "progamming": "programming",
    "programmming": "programming", "compter": "computer", "computr": "computer", "comuter": "computer",
    "sciene": "science", "scince": "science", "technolgy": "technology", "techology": "technology",
    "tecnology": "technology", "artifical": "artificial", "artficial": "artificial", "artifcial": "artificial",
    "intellegence": "intelligence", "intelligance": "intelligence", "intlligence": "intelligence",
    "inteligence": "intelligence", "intelligenc": "intelligence", "machne": "machine", "mahcine": "machine",
    "lerning": "learning", "learnig": "learning", "leraning": "learning", "nueral": "neural", "neual": "neural",
    "netwrok": "network", "newtork": "network", "netowrk": "network", "kubernets": "kubernetes",
    "kuberentes": "kubernetes", "kubernates": "kubernetes", "dokcer": "docker", "dockr": "docker",
    "transfomer": "transformer", "trasformer": "transformer", "tranformer": "transformer",
    "complexty": "complexity", "complexiety": "complexity", "seach": "search", "serch": "search",
    "sortng": "sorting", "arrray": "array", "dictonary": "dictionary", "dictionery": "dictionary",
    "polymorfism": "polymorphism", "polymorhism": "polymorphism", "inheritence": "inheritance",
    "encapsulaton": "encapsulation", "abstracion": "abstraction", "operting": "operating",
    "sytem": "system", "systm": "system", "protocal": "protocol", "securty": "security", "secuirty": "security",
    "cybersecurty": "cybersecurity", "encrytion": "encryption", "encription": "encryption",
    "authentification": "authentication", "authenication": "authentication",
    # mathematics and science
    "mathamatics": "mathematics", "mathematcs": "mathematics", "mathmatics": "mathematics",
    "phisics": "physics", "physcis": "physics", "pysics": "physics", "chemestry": "chemistry",
    "chemisty": "chemistry", "chemistery": "chemistry", "biolgy": "biology", "bilogy": "biology",
    "probablity": "probability", "probabilty": "probability", "statstics": "statistics",
    "statisitcs": "statistics", "percentge": "percentage", "percetage": "percentage", "equaton": "equation",
    "eqution": "equation", "quadractic": "quadratic", "derivitive": "derivative", "intergral": "integral",
    "photosythesis": "photosynthesis", "photosynthsis": "photosynthesis", "photosyntesis": "photosynthesis",
    "respiraton": "respiration", "electrcity": "electricity", "electricty": "electricity",
    "resistnace": "resistance", "voltge": "voltage", "gravty": "gravity",
    # commerce, economics, civics
    "econmics": "economics", "economis": "economics", "acountancy": "accountancy", "accountency": "accountancy",
    "inflaton": "inflation", "intrest": "interest", "intrst": "interest", "histroy": "history",
    "geograpy": "geography", "geogrphy": "geography", "goverment": "government", "govrnment": "government",
    "governmnet": "government", "parliment": "parliament", "parlament": "parliament", "parliamnet": "parliament",
    "constituton": "constitution", "consitution": "constitution", "constitusion": "constitution",
    "constitition": "constitution", "constution": "constitution", "fundemental": "fundamental",
    "fundamantal": "fundamental", "amendmant": "amendment", "ammendment": "amendment",
    "amendement": "amendment", "preamable": "preamble", "preambel": "preamble", "artical": "article",
    "electon": "election", "elction": "election", "commision": "commission", "comission": "commission",
    "minster": "minister", "presedent": "president", "presidant": "president", "governer": "governor",
    "govenor": "governor", "supreem": "supreme", "supream": "supreme", "schme": "scheme", "scheam": "scheme",
    # Indian names and terms
    "adhar": "aadhaar", "aadhar": "aadhaar", "adhaar": "aadhaar",
    "digilockr": "digilocker", "digilocer": "digilocker", "digilokar": "digilocker", "uidia": "uidai",
    "cpgram": "cpgrams", "yojona": "yojana", "gujrat": "gujarat", "gujarath": "gujarat",
    "maharastra": "maharashtra", "maharashtr": "maharashtra", "maharshtra": "maharashtra",
    "maharashra": "maharashtra", "bengluru": "bengaluru", "banglore": "bengaluru", "bangaluru": "bengaluru",
    "bengalore": "bengaluru", "bengalru": "bengaluru", "hydrabad": "hyderabad", "hyderbad": "hyderabad",
    "chenai": "chennai", "chinnai": "chennai", "kolkatta": "kolkata", "mumbay": "mumbai", "delih": "delhi",
    "dehli": "delhi", "odissa": "odisha", "orrisa": "odisha", "bhubneswar": "bhubaneswar",
    "bhubaneshwar": "bhubaneswar", "karnatka": "karnataka", "kerela": "kerala", "rajastan": "rajasthan",
    "rajsthan": "rajasthan", "telengana": "telangana", "telanagana": "telangana",
    "chattisgarh": "chhattisgarh", "chhatisgarh": "chhattisgarh", "jharkand": "jharkhand",
    "uttrakhand": "uttarakhand", "utterakhand": "uttarakhand", "meghalya": "meghalaya", "mizorum": "mizoram",
    "ahemdabad": "ahmedabad", "ahmdabad": "ahmedabad", "ambedker": "ambedkar", "ambedakar": "ambedkar",
    "rabindranth": "rabindranath", "ramanjuan": "ramanujan", "vivekanad": "vivekananda",
}

# Command words that may be fixed inside a maths, calculator or unit-conversion question.
_MATH_COMMAND_WORDS = frozenset({"calculate", "solve", "explain", "what", "the", "percentage", "difference",
                                 "between", "equation", "quadratic", "derivative", "integral", "probability",
                                 "interest", "statistics", "mathematics"})

# Words shorter than this are never fuzzy-corrected: short real words ("pasta") are too often one edit
# away from another real word ("past", "paste"). Short typos are covered by COMMON_TYPOS.
MIN_FUZZY_LEN = 6

# Small built-in vocabulary of clean English and tech words, used as fuzzy targets when the caller
# does not pass the knowledge-base vocabulary.
CORE_VOCAB = frozenset(set(COMMON_TYPOS.values()) | set("""
about above after again against algorithm all also always among analysis answer application approach area
array article artificial average balance bank basic because before best between binary biology book bubble
business calculate capital cell change chemistry class code college company compare complexity computer
concept constitution country current data database definition democracy describe design difference
different digital disadvantages distance economics education election electricity energy engineering
equation example exam explain fact force formula function future geography give government graph heap
history important income india indian information interest internet job kernel knowledge language law learning
length linked list machine market mathematics meaning memory method minister model money motion network
number object operating opposite order parliament people physics planet population power president problem
process program programming project python question queue recursion right river rule salary school science
search security server simple society software solution sort speed stack state structure student study system
table teacher technology test theory thread time tree type understand university value variable water what
when where which while world write
""".split()))

# ---------------------------------------------------------------- span detection

_SKIP_SPAN_RE = re.compile(
    r"```.*?```"                                   # fenced code
    r"|`[^`]*`"                                    # inline code
    r"|\"[^\"\n]*\""                               # double-quoted text
    r"|(?:^|(?<=\s))'[^'\n]+'(?=$|[\s.,;:!?)])"     # single-quoted text (not apostrophes)
    r"|[\w.+-]+@[\w-]+(?:\.[\w-]+)+"               # e-mail address
    r"|(?:https?|ftp)://\S+"                       # URL
    r"|www\.\S+"                                   # bare www address
    r"|\b[\w-]+(?:\.[\w-]+)*\.(?:gov|nic|com|org|net|edu|ac|co|io|ai|in|app|dev)(?:\.[a-z]{2,3})?(?:/\S*)?\b",
    re.S | re.I,
)
_WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
# Characters that, touching a word, mark it as part of an identifier, number, path or compound.
_GLUE = set("_0123456789@#$/\\")

_MATH_RE = re.compile(
    r"^\s*(?:calc|calculate|compute|evaluate|eval|solve|simplify|integrate|differentiate|factori[sz]e|factor|"
    r"expand|convert)\b"
    r"|\d\s*(?:[-+*/^%=x]|\*\*)\s*[\d(.a-z]"
    r"|[a-z]\s*(?:\^|\*\*|=)\s*\d"
    r"|\d\s*(?:%|percent)\s+of\s+\d"
    r"|\b(?:sqrt|log|ln|sin|cos|tan|exp)\s*\("
    r"|\bd/dx\b|\bdy/dx\b"
    r"|^\s*[\d\s.+\-*/^()=%]+\s*$",
    re.I,
)


def _looks_like_math(text: str) -> bool:
    return bool(_MATH_RE.search(text))


def _match_case(template: str, word: str) -> str:
    if template.isupper() and len(template) > 1:
        return word.upper()
    if template[:1].isupper():
        return word[:1].upper() + word[1:]
    return word


def _is_identifier_like(segment: str, start: int, end: int, token: str) -> bool:
    before = segment[start - 1] if start > 0 else ""
    after = segment[end] if end < len(segment) else ""
    after2 = segment[end + 1] if end + 1 < len(segment) else ""
    if before in _GLUE or after in _GLUE:
        return True
    if after in ".-" and after2.isalnum():   # file.py, obj.method, semi-supervised
        return True
    if before in ".-" and start > 1 and segment[start - 2].isalnum():
        return True
    if re.search(r"[a-z][A-Z]", token):       # camelCase
        return True
    return False


# ---------------------------------------------------------------- vocabulary and fuzzy index

class _Vocab:
    """Known words (never corrected) and fuzzy targets (clean, frequent words), with a lookup index."""

    MIN_TARGET_COUNT = 3

    def __init__(self, counts: Mapping[str, int]):
        self.counts: Dict[str, int] = {}
        for w, c in counts.items():
            w = str(w).lower()
            if w.isalpha():
                self.counts[w] = self.counts.get(w, 0) + int(c)
        for w in CORE_VOCAB:
            self.counts.setdefault(w, self.MIN_TARGET_COUNT)
        self.known = set(self.counts) | PROTECTED_WORDS
        self._index: Optional[Dict[str, set]] = None
        self._by_len: Optional[Dict[Tuple[str, int], list]] = None

    def is_known(self, w: str) -> bool:
        if w in self.known:
            return True
        for suffix, repl in (("ies", "y"), ("es", ""), ("s", ""), ("ed", ""), ("ed", "e"), ("ing", ""), ("ing", "e"),
                             ("ly", ""), ("er", ""), ("est", "")):
            if w.endswith(suffix) and len(w) - len(suffix) >= 3 and (w[: len(w) - len(suffix)] + repl) in self.known:
                return True
        return False

    def _targets(self):
        for w, c in self.counts.items():
            if 4 <= len(w) <= 24 and (c >= self.MIN_TARGET_COUNT or w in CORE_VOCAB or w in PROTECTED_WORDS):
                yield w, c

    def _build(self):
        index: Dict[str, set] = {}
        by_len: Dict[Tuple[str, int], list] = {}
        for w, _ in self._targets():
            index.setdefault(w, set()).add(w)
            for i in range(len(w)):
                index.setdefault(w[:i] + w[i + 1:], set()).add(w)
            by_len.setdefault((w[0], len(w)), []).append(w)
        self._index, self._by_len = index, by_len

    def candidates(self, w: str) -> list:
        """Target words within one edit of w (two for words of 9+ letters), best first."""
        if self._index is None:
            self._build()
        found = set(self._index.get(w, ()))
        for i in range(len(w)):
            found |= self._index.get(w[:i] + w[i + 1:], set())
        scored = [(d, t) for t in found if (d := _distance(w, t)) <= 1]
        if not scored and len(w) >= 9:
            pool = []
            for n in range(len(w) - 2, len(w) + 3):
                pool.extend(self._by_len.get((w[0], n), ()))
            if _rf_process is not None and pool:
                hits = _rf_process.extract(w, pool, scorer=_OSA.distance, score_cutoff=2, limit=8)
                scored = [(int(d), t) for t, d, _ in hits]
            else:
                scored = [(d, t) for t in pool if (d := _distance(w, t)) <= 2]
        scored.sort(key=lambda x: (x[0], -self.counts.get(x[1], 0)))
        return scored


def _same_start(a: str, b: str) -> bool:
    return a[0] == b[0] or (len(a) > 1 and len(b) > 1 and a[0] == b[1] and a[1] == b[0])


_VOCAB_CACHE: Dict[int, Tuple[object, _Vocab]] = {}
_DEFAULT_VOCAB: Optional[_Vocab] = None


def _vocab_for(extra_vocab) -> _Vocab:
    global _DEFAULT_VOCAB
    if extra_vocab is None:
        if _DEFAULT_VOCAB is None:
            _DEFAULT_VOCAB = _Vocab({})
        return _DEFAULT_VOCAB
    key = id(extra_vocab)
    hit = _VOCAB_CACHE.get(key)
    if hit is not None and hit[0] is extra_vocab:
        return hit[1]
    counts = extra_vocab if isinstance(extra_vocab, Mapping) else Counter(str(w).lower() for w in extra_vocab)
    vocab = _Vocab(counts)
    if len(_VOCAB_CACHE) >= 4:
        _VOCAB_CACHE.clear()
    _VOCAB_CACHE[key] = (extra_vocab, vocab)
    return vocab


def build_vocab(texts: Iterable[str]) -> Counter:
    """Word counts from texts (for example every question and answer in the knowledge base)."""
    counts: Counter = Counter()
    for t in texts:
        counts.update(re.findall(r"[a-z]{2,}", str(t).lower()))
    return counts


# ---------------------------------------------------------------- public API

def autocorrect_query(text: str, extra_vocab: Optional[Union[Mapping[str, int], Iterable[str]]] = None) -> Tuple[str, bool]:
    """Returns (corrected_text, changed). `changed` is True only when a word was really replaced
    (not for a case-only difference). `extra_vocab` is a word -> count mapping (or a list of words),
    usually the knowledge-base vocabulary; it adds known words and fuzzy targets."""
    if not text or not isinstance(text, str) or not text.strip():
        return text, False
    vocab = _vocab_for(extra_vocab)
    math_mode = _looks_like_math(text)

    # Split into editable segments and spans that must stay exactly as typed.
    pieces = []
    pos = 0
    for m in _SKIP_SPAN_RE.finditer(text):
        if m.start() > pos:
            pieces.append((True, text[pos:m.start()]))
        pieces.append((False, m.group(0)))
        pos = m.end()
    if pos < len(text):
        pieces.append((True, text[pos:]))

    # First pass: find each word, whether it is known, and its curated fix.
    words = []  # (piece index, start, end, token)
    for pi, (editable, seg) in enumerate(pieces):
        if not editable:
            continue
        for m in _WORD_RE.finditer(seg):
            tok = m.group(0)
            if not _is_identifier_like(seg, m.start(), m.end(), tok):
                words.append((pi, m.start(), m.end(), tok))
    alpha = [w for w in words if "'" not in w[3]]
    unknown = [w for w in alpha if w[3].lower() not in COMMON_TYPOS and not vocab.is_known(w[3].lower())]
    # Fuzzy fixes only when the question is mostly real words, so gibberish is never "fixed".
    allow_fuzzy = not math_mode and alpha and len(unknown) * 2 <= len(alpha)

    replacements: Dict[Tuple[int, int], Tuple[int, str]] = {}
    first_word = words[0] if words else None
    for pi, start, end, tok in words:
        low = tok.lower()
        if low in PROTECTED_WORDS or "'" in tok:
            continue
        fix = COMMON_TYPOS.get(low)
        if fix is not None:
            if math_mode and fix not in _MATH_COMMAND_WORDS:
                continue
            replacements[(pi, start)] = (end, _match_case(tok, fix))
            continue
        if not allow_fuzzy or len(low) < MIN_FUZZY_LEN or vocab.is_known(low):
            continue
        # A capitalised word in the middle of a sentence or an ALL-CAPS word is likely a name or acronym.
        if tok.isupper() or (tok[0].isupper() and (pi, start, end, tok) != first_word):
            continue
        cands = [(d, t) for d, t in vocab.candidates(low) if _same_start(low, t) and t != low]
        if not cands:
            continue
        best_d = cands[0][0]
        best = [t for d, t in cands if d == best_d]
        if len(best) > 1:
            top, second = vocab.counts.get(best[0], 0), vocab.counts.get(best[1], 0)
            if top < 5 * max(second, 1):
                continue  # ambiguous: leave the word as typed
        replacements[(pi, start)] = (end, _match_case(tok, best[0]))

    if not replacements:
        return text, False
    out = []
    changed = False
    for pi, (editable, seg) in enumerate(pieces):
        if not editable:
            out.append(seg)
            continue
        buf, last = [], 0
        for (rpi, start), (end, new) in sorted((k, v) for k, v in replacements.items() if k[0] == pi):
            buf.append(seg[last:start])
            buf.append(new)
            if new.lower() != seg[start:end].lower():
                changed = True
            last = end
        buf.append(seg[last:])
        out.append("".join(buf))
    corrected = "".join(out)
    return (corrected, True) if changed else (text, False)
