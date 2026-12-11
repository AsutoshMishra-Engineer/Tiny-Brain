// Tiny Brain India-first Autocorrect & Protected Proper-Noun Engine.
// Eliminates browser false-positive spellcheck noise on Indian names, states, personalities, and
// countries while accurately repairing common English, technical, and Indian typos.
(function (root) {
  "use strict";

  // Words that must NEVER be altered or flagged as misspellings (countries, Indian states/cities,
  // famous Indian personalities, government schemes, exams, languages, cultural & core tech terms).
  const PROTECTED_WORDS = new Set([
    // Countries & nationalities
    "india", "bharat", "hindustan", "indian", "usa", "uk", "uae", "china", "chinese", "japan", "japanese",
    "russia", "russian", "france", "french", "germany", "german", "italy", "italian", "spain", "spanish",
    "canada", "australia", "brazil", "mexico", "argentina", "singapore", "malaysia", "indonesia", "thailand",
    "vietnam", "philippines", "korea", "taiwan", "nepal", "bhutan", "bangladesh", "sri", "lanka", "maldives",
    "pakistan", "afghanistan", "iran", "iraq", "israel", "saudi", "arabia", "qatar", "oman", "kuwait",
    "egypt", "nigeria", "kenya", "ukraine", "poland", "netherlands", "sweden", "norway", "switzerland",
    "portugal", "greece", "turkey", "england", "britain", "british", "europe", "asia", "africa", "america",

    // Indian States, UTs & major cities
    "odisha", "orissa", "maharashtra", "gujarat", "rajasthan", "punjab", "haryana", "himachal",
    "uttarakhand", "uttar", "pradesh", "madhya", "bihar", "jharkhand", "jharkhand", "chhattisgarh",
    "bengal", "assam", "meghalaya", "manipur", "mizoram", "nagaland", "tripura", "sikkim", "arunachal",
    "goa", "karnataka", "kerala", "tamil", "nadu", "andhra", "telangana", "ladakh", "jammu", "kashmir",
    "delhi", "puducherry", "chandigarh", "lakshadweep", "andaman", "nicobar", "daman", "diu", "dadra", "haveli",
    "mumbai", "bengaluru", "bangalore", "chennai", "kolkata", "hyderabad", "ahmedabad", "pune", "jaipur",
    "lucknow", "kanpur", "nagpur", "indore", "bhopal", "visakhapatnam", "patna", "vadodara", "surat",
    "ludhiana", "agra", "nashik", "varanasi", "prayagraj", "ayodhya", "meerut", "rajkot", "srinagar",
    "amritsar", "jodhpur", "madurai", "coimbatore", "kochi", "thiruvananthapuram", "kozhikode", "thrissur",
    "guwahati", "bhubaneswar", "cuttack", "rourkela", "puri", "sambalpur", "berhampur", "ranchi", "jamshedpur",
    "dhanbad", "raipur", "bilaspur", "shimla", "dehradun", "haridwar", "gangtok", "imphal", "aizawl",
    "kohima", "agartala", "itanagar", "shillong", "vijayawada", "tirupati", "mysuru", "mangaluru", "hubballi",

    // Famous Indian personalities (historical, constitutional, scientific, cultural, public)
    "mahatma", "gandhi", "mohandas", "karamchand", "ambedkar", "bhimrao", "ramji", "subhas", "chandra", "bose",
    "netaji", "bhagat", "singh", "sukhdev", "rajguru", "azad", "chandrashekhar", "jawaharlal", "nehru",
    "sardar", "vallabhbhai", "patel", "lal", "bahadur", "shastri", "rajendra", "prasad", "radhakrishnan",
    "zakir", "husain", "kalam", "apj", "abdul", "tilak", "gokhale", "lajpat", "savarkar", "vivekananda",
    "ramakrishna", "paramahamsa", "dayananda", "saraswati", "vidyasagar", "ishwar", "roymohan", "raja",
    "tagore", "rabindranath", "abanindranath", "bankim", "chattopadhyay", "premchand", "kalidasa", "kabir",
    "mirabai", "tulsidas", "surdas", "tukaram", "nanak", "gobind", "shankara", "adi", "shankaracharya",
    "madhvacharya", "ramanuja", "chanakya", "kautilya", "ashoka", "chandragupta", "maurya", "samudragupta",
    "harshavardhana", "akbar", "birbal", "shivaji", "maharana", "pratap", "laxmibai", "ahilyabai", "holkar",
    "ranjit", "tipu", "sultan", "aryabhata", "varahamihira", "bhaskara", "brahmagupta", "sushruta", "charaka",
    "nagarjuna", "ramanujan", "raman", "bose", "satyendra", "jagadish", "meghnad", "saha", "bhabha", "homi",
    "vikram", "sarabhai", "visvesvaraya", "swaminathan", "kurien", "verghese", "tata", "jrd", "ratan",
    "droupadi", "murmu", "narendra", "modi", "manmohan", "atal", "bihari", "vajpayee", "indira", "narayanan",
    "pranab", "mukherjee", "kovind", "mohan", "charan", "majhi", "naveen", "patnaik", "mamata", "banerjee",
    "kejriwal", "nitish", "stalin", "fadnavis", "yogi", "adityanath", "rajnath", "nirmala", "sitharaman",
    "jaishankar", "sreedharan", "amartya", "sen", "tendulkar", "sachin", "kohli", "virat", "dhoni", "rohit",
    "sharma", "neeraj", "chopra", "sindhu", "viswanathan", "anand", "chhetri", "sunil", "lata", "mangeshkar",
    "kishore", "asha", "bhosle", "bismillah", "zakir", "hussain", "ravi", "shankar", "satyajit", "ray",

    // Indian governance, laws, DPI, exams, rivers, languages & terms
    "aadhaar", "uidai", "digilocker", "cpgrams", "umang", "upi", "bhim", "npci", "rupay", "ifsc", "neft",
    "rtgs", "imps", "gst", "cgst", "sgst", "igst", "itr", "epfo", "esic", "ayushman", "isro", "drdo", "barc",
    "csir", "iisc", "iit", "nit", "iiit", "aiims", "rbi", "sebi", "irdai", "nabard", "niti", "aayog",
    "upsc", "ssc", "ibps", "cat", "gate", "jee", "neet", "cuet", "cbse", "ncert", "icse", "ugc", "aicte",
    "nmc", "icmr", "fssai", "cert", "bns", "bnss", "bsa", "ipc", "crpc", "rti", "dpdp", "lokpal", "cag",
    "eci", "nhrc", "cvc", "nalsa", "mgnrega", "pmay", "pmjdy", "mudra", "swachh", "khelo", "panchayat",
    "panchayati", "sabha", "rajya", "lok", "vidhan", "sarpanch", "gram", "tehsil", "taluka", "zila",
    "parishad", "rupee", "rupees", "inr", "lakh", "lakhs", "crore", "crores", "paisa", "paise", "ist",
    "kharif", "rabi", "zaid", "monsoon", "himalaya", "himalayan", "ganga", "yamuna", "brahmaputra", "godavari",
    "krishna", "kaveri", "narmada", "tapi", "mahanadi", "sutlej", "indus", "aravalli", "vindhya", "satpura",
    "sahayadri", "ghats", "sundarbans", "chilika", "loktak", "keoladeo", "siachen", "konkan", "malabar",
    "coromandel", "deccan", "regur", "jhum", "diwali", "holi", "pongal", "onam", "bihu", "baisakhi",
    "dussehra", "navratri", "eid", "gurpurab", "ugadi", "makar", "sankranti", "bharatanatyam", "kathakali",
    "kathak", "odissi", "kuchipudi", "manipuri", "mohiniyattam", "sattriya", "hindustani", "carnatic",
    "raga", "tala", "shruti", "sitar", "tabla", "veena", "ayurveda", "yoga", "pranayama", "vedanta",
    "advaita", "dvaita", "nyaya", "samkhya", "purusha", "prakriti", "brahman", "atman", "dharma", "satyagraha",
    "swadeshi", "swaraj", "ahimsa", "panchsheel", "sanskrit", "hindi", "odia", "bengali", "marathi",
    "gujarati", "punjabi", "telugu", "kannada", "malayalam", "urdu", "assamese", "maithili", "santhali",
    "bodo", "dogri", "konkani", "nepali", "sindhi", "kashmiri", "madhubani", "warli", "kalamkari",
    "harappa", "mohenjo", "daro", "dholavira", "lothal", "sarnath", "nalanda", "takshashila", "ajanta", "ellora",

    // Core CS / Web / AI abbreviations & terms
    "python", "javascript", "typescript", "pytorch", "tensorflow", "fastapi", "uvicorn", "pydantic",
    "numpy", "pandas", "scipy", "sklearn", "matplotlib", "react", "nextjs", "nodejs", "vite", "tailwind",
    "docker", "kubernetes", "k8s", "terraform", "ansible", "nginx", "redis", "postgres", "postgresql",
    "mongodb", "sqlite", "mysql", "mariadb", "cassandra", "kafka", "rabbitmq", "graphql", "grpc", "oauth",
    "jwt", "pkce", "cors", "csrf", "xss", "ssrf", "idor", "rbac", "abac", "ddos", "tls", "ssl", "cdn", "dns",
    "http", "https", "tcp", "udp", "quic", "websocket", "websockets", "asyncio", "async", "await", "pytest",
    "git", "github", "gitlab", "linux", "ubuntu", "debian", "epoll", "kqueue", "regex", "json", "yaml", "csv",
    "xlsx", "pdf", "docx", "html", "css", "sql", "nosql", "orm", "dijkstra", "quicksort", "mergesort", "heapsort",
    "trie", "dfs", "bfs", "avl", "bcnf", "mvcc", "acid", "cap", "llm", "llms", "rag", "lora", "qlora", "rlhf",
    "relu", "gelu", "softmax", "sigmoid", "lstm", "gru", "cnn", "rnn", "gan", "vae", "vit", "yolo", "mlops",
    "tfidf", "bm25", "faiss", "hnsw", "cli", "api", "apis", "rest", "sdk", "wasm", "ui", "ux",
    "cm", "pm", "vp", "cji", "mla", "mp", "ias", "ips", "ifs", "dob", "vs", "ok", "hi", "hey", "bye",
  ]);

  // High-confidence direct typo dictionary (lowercase key -> corrected token).
  const TYPO_MAP = {
    // Question starters & common chat typos
    whst: "what", waht: "what", wht: "what", wat: "what", whatt: "what",
    hw: "how", hwo: "how", whre: "where", whr: "where", wehre: "where",
    whn: "when", whne: "when", wehn: "when",
    wich: "which", whch: "which", whihc: "which",
    whos: "whose",
    explian: "explain", expalin: "explain", explan: "explain", explane: "explain",
    defin: "define", defne: "define", defination: "definition", defintion: "definition",
    descibe: "describe", decribe: "describe", discription: "description",
    sumarize: "summarize", summarze: "summarize", summry: "summary", sumary: "summary",
    compair: "compare", comapre: "compare", comparision: "comparison",
    diffrence: "difference", differnce: "difference", difrence: "difference", diference: "difference",
    caluclate: "calculate", calulate: "calculate", calcualte: "calculate", calclate: "calculate",
    simplfy: "simplify", simlify: "simplify", simplier: "simpler",
    exmaple: "example", exampel: "example", exampl: "example",
    qestion: "question", queston: "question", qustion: "question",
    answr: "answer", anwer: "answer", anser: "answer",
    detial: "detail", detials: "details", deatil: "detail", deatils: "details",
    chekc: "check", chck: "check",
    curent: "current", curret: "current", currnet: "current",
    offical: "official", oficial: "official", ofical: "official",
    websit: "website", webiste: "website", webstie: "website", wbesite: "website",
    protal: "portal", portl: "portal",
    pleas: "please", plese: "please", plase: "please",
    becuase: "because", becoz: "because", beacuse: "because",
    betwen: "between", betweem: "between",
    advantge: "advantage", advantges: "advantages", disadvantge: "disadvantage",
    implemnt: "implement", implment: "implement", implementaton: "implementation",
    wrte: "write", wirte: "write", wriet: "write",
    fucntion: "function", functon: "function", funciotn: "function", fnction: "function",
    progam: "program", progamming: "programming", progrmaming: "programming", programing: "programming",
    languge: "language", langauge: "language", lanugage: "language",
    algoritm: "algorithm", algrithm: "algorithm", algorthm: "algorithm", algorithim: "algorithm",
    databse: "database", datbase: "database", databes: "database",
    netwrok: "network", netowrk: "network", netwrk: "network",
    securty: "security", secrity: "security", seucrity: "security",
    intlligence: "intelligence", inteligence: "intelligence", inteligense: "intelligence",
    artifical: "artificial", artficial: "artificial", artificail: "artificial",
    machne: "machine", mahine: "machine", machien: "machine",
    lerning: "learning", learing: "learning", learnign: "learning",
    transfomer: "transformer", transfromer: "transformer",
    pythn: "python", pyhton: "python", pytohn: "python", ptyhon: "python",
    javascrpt: "javascript", javascritp: "javascript", javscript: "javascript",
    typscript: "typescript", typescrpt: "typescript",
    dockr: "docker", doker: "docker",
    kubernets: "kubernetes", kuberentes: "kubernetes", kubrenetes: "kubernetes",
    reacts: "react",
    histroy: "history", hitory: "history", hisotry: "history",
    geogrpahy: "geography", geograpy: "geography", geogaphy: "geography",
    econmics: "economics", ecnomics: "economics", econimics: "economics",
    chemsitry: "chemistry", chemstry: "chemistry", chemisrty: "chemistry",
    physcs: "physics", phsyics: "physics", pysic: "physics",
    mathmatics: "mathematics", mathmatcs: "mathematics", mathemtics: "mathematics",
    biolgoy: "biology", biolgy: "biology", bioogy: "biology",
    scince: "science", sceince: "science", sciense: "science",
    sysyem: "system", systm: "system", sytem: "system",
    structre: "structure", strucuture: "structure",
    complier: "compiler", comiler: "compiler",
    operatng: "operating", oprating: "operating",
    archtecture: "architecture", architecure: "architecture",
    constituton: "constitution", constiution: "constitution", constituiton: "constitution",
    parliment: "parliament", parilament: "parliament", parliamentry: "parliamentary",
    goverment: "government", govrnment: "government", govermnt: "government", governemnt: "government",
    miniser: "minister", minster: "minister", minstr: "minister",
    presdent: "president", presidnt: "president",
    supreem: "supreme", suprem: "supreme",
    fundamntal: "fundamental", fundamentl: "fundamental",
    amndment: "amendment", amendmnt: "amendment",

    // Indian places, states, docs & names typos
    inda: "india", idnia: "india", indan: "indian",
    adhar: "aadhaar", aadhar: "aadhaar", adhaar: "aadhaar", aaddhar: "aadhaar", aadharcard: "aadhaar",
    digiloker: "digilocker", digilokcer: "digilocker",
    cybercirme: "cybercrime", cybercrine: "cybercrime",
    gujrat: "gujarat", gujarath: "gujarat",
    maharastra: "maharashtra", maharashra: "maharashtra",
    chattisgarh: "chhattisgarh", chhatisgarh: "chhattisgarh",
    jharkand: "jharkhand",
    uttrakhand: "uttarakhand", uttaranchal: "uttarakhand",
    rajastan: "rajasthan", rajashtan: "rajasthan",
    orrisa: "odisha", odisa: "odisha", oddisha: "odisha",
    bengluru: "bengaluru", banglore: "bengaluru", bengalure: "bengaluru",
    kolkatta: "kolkata", calcuta: "kolkata",
    hydrabad: "hyderabad", hyderbad: "hyderabad",
    ahemdabad: "ahmedabad", ahmdabad: "ahmedabad",
    bhubaneshwar: "bhubaneswar", bhuvaneswar: "bhubaneswar", bhubanewar: "bhubaneswar",
    chenai: "chennai", mambai: "mumbai", mubai: "mumbai", dehli: "delhi", dilli: "delhi",
    varansi: "varanasi", lucknw: "lucknow", jaypur: "jaipur",
    ghandhi: "gandhi", gandhiji: "gandhi",
    ambedker: "ambedkar", ambedakr: "ambedkar",
    chanakaya: "chanakya", chankya: "chanakya",
    subhash: "subhas",
    panjayat: "panchayat", panchayath: "panchayat",
    incometax: "income tax",
  };

  // Safe common vocabulary for single-edit Damerau-Levenshtein repair on 5+ char words.
  const COMMON_VOCAB = [
    ...PROTECTED_WORDS,
    "about", "above", "account", "acid", "action", "active", "actual", "actually", "address", "advantage",
    "advantages", "against", "agreement", "algebra", "algorithm", "algorithms", "almost", "already", "always",
    "amendment", "amendments", "amount", "analysis", "anatomy", "ancient", "angle", "animal", "annual", "another",
    "answer", "answers", "appeal", "application", "applied", "apply", "approach", "architecture", "area", "argument",
    "arithmetic", "array", "arrays", "article", "articles", "artificial", "atomic", "attack", "attention", "audit",
    "authentication", "authorization", "average", "balance", "balanced", "banking", "based", "basic", "battle",
    "because", "before", "behavior", "behavioral", "being", "below", "benefits", "between", "binary", "biodiversity",
    "biology", "biotech", "block", "board", "books", "border", "branch", "bridge", "browser", "budget", "buffer",
    "build", "building", "business", "button", "cache", "caching", "calculate", "calculation", "calculus", "callback",
    "capital", "carbon", "career", "cause", "causes", "census", "central", "century", "certificate", "chain",
    "change", "changes", "character", "check", "chemical", "chemistry", "chief", "circuit", "citizen", "citizens",
    "civil", "class", "classical", "client", "climate", "cloud", "cluster", "coding", "commerce", "commission",
    "committee", "common", "company", "compare", "comparison", "compiler", "complex", "complexity", "component",
    "components", "compound", "computer", "concept", "concrete", "concurrency", "condition", "conflict", "connect",
    "consensus", "conservation", "consistency", "consistent", "constitution", "constitutional", "consumer",
    "container", "containers", "content", "context", "control", "conversion", "convert", "cookie", "cookies",
    "costing", "council", "counter", "country", "countries", "court", "courts", "create", "credit", "crime",
    "critical", "crops", "crust", "culture", "currency", "current", "curve", "custom", "cycle", "damage", "database",
    "databases", "decimal", "decision", "decoder", "deep", "default", "define", "definition", "demand", "democracy",
    "density", "deployment", "derivative", "derivatives", "describe", "design", "detail", "details", "development",
    "device", "diagram", "difference", "differences", "digital", "dijkstra", "directive", "disaster", "disease",
    "distance", "distributed", "division", "document", "domain", "download", "driver", "dynamic", "earth",
    "earthquake", "ecology", "economic", "economics", "economy", "ecosystem", "education", "effect", "effective",
    "efficiency", "election", "elections", "electric", "electricity", "electron", "electronic", "electronics",
    "element", "elements", "emergency", "empire", "encryption", "energy", "engine", "engineer", "engineering",
    "english", "entropy", "environment", "environmental", "equation", "equations", "error", "ethics", "european",
    "event", "example", "examples", "exception", "exchange", "executive", "experiment", "explain", "explained",
    "explanation", "export", "expression", "factor", "factory", "failure", "federal", "federalism", "feedback",
    "field", "files", "filter", "finance", "financial", "firewall", "first", "fixed", "float", "fluid", "focus",
    "force", "foreign", "forest", "format", "formula", "found", "foundation", "frame", "framework", "freedom",
    "frequency", "friction", "function", "functions", "fundamental", "future", "gateway", "general", "generate",
    "genetics", "geography", "geometry", "global", "google", "governance", "government", "grammar", "graph",
    "graphs", "gravity", "great", "green", "ground", "group", "growth", "guide", "hardware", "hashing", "health",
    "heart", "heat", "helpline", "highway", "history", "house", "human", "humanities", "hybrid", "hydrology",
    "identity", "image", "immunology", "impact", "implement", "implementation", "important", "income", "index",
    "indexes", "indigenous", "industrial", "industry", "inflation", "infrastructure", "inheritance", "input",
    "insert", "inside", "install", "instance", "institutions", "instruction", "integer", "integration",
    "intelligence", "interest", "interface", "internal", "internet", "interview", "intrinsic", "inversion",
    "investment", "irrigation", "isolation", "issue", "issues", "judgment", "judicial", "justice", "kernel",
    "keyboard", "kinetic", "knowledge", "label", "labor", "language", "languages", "latency", "later", "latest",
    "layer", "layers", "leader", "learning", "legal", "legislative", "legislature", "length", "letter", "level",
    "liability", "liberty", "library", "light", "limit", "linear", "linked", "linux", "liquid", "listed",
    "literature", "local", "location", "logic", "logical", "login", "machine", "macro", "magnetic", "major",
    "management", "mandate", "mangrove", "manufacturing", "market", "marketing", "mass", "material", "materials",
    "mathematical", "mathematics", "matrix", "matter", "meaning", "measure", "mechanics", "mechanism", "medical",
    "medicine", "memory", "mental", "merge", "message", "metal", "method", "methods", "metric", "micro", "middle",
    "migration", "military", "mineral", "minimum", "minister", "ministers", "ministry", "minor", "mirror", "mobile",
    "model", "models", "modern", "module", "molecular", "molecule", "monetary", "money", "monopoly", "month",
    "moral", "motion", "motivation", "motor", "mountain", "movement", "multi", "multiple", "municipal", "music",
    "mutual", "national", "natural", "nature", "negative", "network", "networking", "networks", "neural", "neutral",
    "newton", "nominal", "normal", "north", "nuclear", "number", "numbers", "numeric", "object", "ocean", "office",
    "official", "offline", "online", "operating", "operation", "operator", "optics", "optimal", "optimization",
    "option", "order", "organic", "organization", "origin", "original", "output", "overflow", "oxide", "oxygen",
    "ozone", "packet", "pagination", "parallel", "parameter", "parameters", "parliament", "parliamentary",
    "parser", "partial", "particle", "party", "password", "patent", "pathology", "pattern", "patterns", "payment",
    "pediatrics", "people", "percent", "percentage", "performance", "period", "periodic", "permission", "person",
    "personal", "pharmacology", "phase", "philosophy", "phoneme", "photo", "photosynthesis", "physical", "physics",
    "physiology", "pipeline", "planet", "planning", "plant", "plants", "plasma", "plastic", "plate", "platform",
    "poetry", "point", "pointer", "policy", "political", "politics", "polity", "pollution", "polymer", "pooling",
    "population", "portal", "portals", "positive", "potential", "power", "powers", "practice", "preamble",
    "precision", "predict", "pressure", "prevent", "price", "prices", "primary", "prime", "principle",
    "principles", "priority", "privacy", "private", "probability", "problem", "problems", "procedure", "process",
    "processing", "processor", "product", "production", "profile", "profit", "program", "programming", "programs",
    "project", "promise", "proof", "property", "proportion", "protect", "protection", "protein", "protocol",
    "province", "provinces", "proxy", "psychology", "public", "purpose", "quadratic", "quality", "quant",
    "quantity", "quantum", "quarter", "query", "question", "questions", "queue", "quick", "quote", "radiation",
    "rainfall", "random", "range", "ranking", "ratio", "rational", "react", "reaction", "reading", "ready", "real",
    "reality", "reason", "reasoning", "recall", "receiver", "recent", "record", "recursion", "reduce", "reference",
    "reform", "reforms", "region", "regional", "register", "regression", "regular", "regulation", "relation",
    "relative", "release", "relief", "religion", "remote", "remove", "render", "renewable", "repeat", "replace",
    "replication", "report", "representation", "republic", "request", "require", "requirement", "research",
    "reserve", "resident", "resistance", "resolution", "resolve", "resource", "resources", "response",
    "responsibility", "result", "results", "retaining", "retention", "return", "revenue", "reverse", "review",
    "revolution", "right", "rights", "river", "rivers", "robot", "robotics", "rocket", "rolling", "rotation",
    "route", "router", "routing", "rules", "running", "runtime", "safety", "salary", "sample", "sandbox", "satellite",
    "scalar", "scale", "scaling", "schedule", "schema", "scheme", "school", "science", "sciences", "scientific",
    "scope", "score", "script", "sculpture", "search", "season", "second", "secondary", "secret", "section",
    "security", "select", "selection", "semantic", "semiconductor", "sensor", "sentence", "separate", "sequence",
    "serial", "server", "servers", "service", "services", "session", "sessions", "shadow", "shallow", "share",
    "sharding", "shear", "shell", "shift", "short", "shortest", "should", "signal", "signals", "significance",
    "silicon", "simple", "simpler", "simplify", "simulation", "single", "slider", "slope", "small", "smart",
    "social", "society", "sociology", "socket", "software", "solar", "solid", "solution", "solutions", "solve",
    "solver", "sorting", "sound", "source", "south", "space", "special", "species", "speech", "speed", "spring",
    "stack", "stage", "standard", "standards", "start", "state", "states", "static", "statistics", "status",
    "statute", "steady", "steel", "storage", "store", "stream", "streaming", "stress", "strict", "string",
    "strings", "strong", "structural", "structure", "structures", "student", "students", "study", "style",
    "subject", "subjects", "submit", "subsidy", "sugar", "summary", "summer", "supply", "support", "supreme",
    "surface", "surgery", "survey", "sustainable", "switch", "symbol", "symbolic", "symmetric", "synchronous",
    "syntax", "synthesis", "system", "systems", "table", "tables", "target", "taxation", "taxes", "teacher",
    "teaching", "technical", "technique", "technology", "temperature", "temple", "tensor", "terms", "testing",
    "theory", "thermal", "thermo", "thermodynamics", "thinking", "third", "thread", "threads", "three",
    "threshold", "throughput", "ticket", "timeout", "timer", "title", "token", "tokens", "tolerance", "topics",
    "topology", "torque", "total", "trace", "tracing", "trade", "tradition", "traffic", "train", "training",
    "transaction", "transactions", "transfer", "transform", "transformer", "transformers", "transition",
    "translate", "transport", "travel", "treaty", "trees", "trend", "trial", "triangle", "tribal", "trigonometry",
    "truth", "tunnel", "turbine", "typing", "under", "understand", "union", "unique", "units", "universal",
    "universe", "university", "update", "upload", "urban", "usage", "users", "using", "utilitarian", "valid",
    "validation", "value", "values", "variable", "variables", "vector", "vectors", "velocity", "vendor", "verify",
    "version", "versus", "vertical", "video", "village", "virtual", "vision", "voltage", "volume", "voting",
    "water", "waves", "wealth", "weather", "website", "websites", "weight", "weights", "welfare", "western",
    "wheat", "where", "which", "while", "whose", "window", "winter", "without", "woman", "women", "worker",
    "workers", "working", "works", "world", "write", "writing", "wrong", "yield", "young", "zero",
  ];

  // Index COMMON_VOCAB by length for fast candidate filtering.
  const BY_LEN = new Map();
  for (const w of COMMON_VOCAB) {
    const k = w.toLowerCase();
    const list = BY_LEN.get(k.length);
    if (list) list.push(k);
    else BY_LEN.set(k.length, [k]);
  }

  function isDamerauOne(a, b) {
    const la = a.length, lb = b.length;
    if (Math.abs(la - lb) > 1) return false;
    if (la === lb) {
      let diff = -1;
      for (let i = 0; i < la; i++) {
        if (a[i] === b[i]) continue;
        if (diff === -1) diff = i;
        else if (i === diff + 1 && a[diff] === b[i] && a[i] === b[diff]) {
          return a.slice(i + 1) === b.slice(i + 1);
        } else return false;
      }
      return diff !== -1;
    }
    const shorter = la < lb ? a : b;
    const longer = la < lb ? b : a;
    let i = 0, j = 0, skipped = false;
    while (i < shorter.length && j < longer.length) {
      if (shorter[i] === longer[j]) { i++; j++; continue; }
      if (skipped) return false;
      skipped = true;
      j++;
    }
    return true;
  }

  function matchCase(source, target) {
    if (!source || !target) return target;
    if (source.toUpperCase() === source && source.length > 1) return target.toUpperCase();
    if (/^[A-Z][a-z]/.test(source)) {
      return target.split(" ").map((w) => w ? w[0].toUpperCase() + w.slice(1) : w).join(" ");
    }
    return target;
  }

  function fuzzyWord(low) {
    if (low.length < 5 || PROTECTED_WORDS.has(low)) return null;
    const matches = [];
    for (const len of [low.length, low.length - 1, low.length + 1]) {
      const bucket = BY_LEN.get(len);
      if (!bucket) continue;
      for (const cand of bucket) {
        if (cand[0] === low[0] && isDamerauOne(low, cand)) {
          matches.push(cand);
          if (matches.length > 1) break;
        }
      }
      if (matches.length > 1) break;
    }
    return matches.length === 1 ? matches[0] : null;
  }

  // Protected regions: URLs, emails, backtick spans, quoted strings, and math expressions.
  const SKIP_SPAN_RE = /`[^`\n]+`|"(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|https?:\/\/\S+|(?:www\.|[a-z0-9-]+\.)+[a-z]{2,}(?:\/\S*)?|[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}/gi;
  const MATH_QUERY_RE = /^\s*(?:calc|calculate|evaluate|solve|compute|convert)?\s*[\d(][\d\s.+\-*/^()%]*$/i;

  function correctSegment(seg, edits) {
    // Only inspect pure ASCII alphabetic tokens surrounded by non-identifier boundaries (so snake_case /
    // camelCase identifiers like my_var or getName stay untouched).
    return seg.replace(/(?<![A-Za-z0-9_])[A-Za-z]{2,}(?![A-Za-z0-9_])/g, (word) => {
      const low = word.toLowerCase();
      if (PROTECTED_WORDS.has(low)) return word;
      // Preserve intentional mixed/uppercase identifiers or short abbreviations like API / DNA.
      if (/[A-Z].*[A-Z]/.test(word) && word.length <= 5) return word;
      if (/[a-z][A-Z]/.test(word)) return word;
      let fixed = Object.prototype.hasOwnProperty.call(TYPO_MAP, low) ? TYPO_MAP[low] : fuzzyWord(low);
      if (!fixed || fixed === low) return word;
      const styled = matchCase(word, fixed);
      edits.push({ from: word, to: styled });
      return styled;
    });
  }

  function correctQuery(text) {
    const raw = String(text || "");
    if (!raw.trim() || MATH_QUERY_RE.test(raw.trim())) {
      return { original: raw, corrected: raw, changed: false, edits: [] };
    }
    const edits = [];
    let out = "";
    let pos = 0;
    let m;
    SKIP_SPAN_RE.lastIndex = 0;
    while ((m = SKIP_SPAN_RE.exec(raw))) {
      if (m.index > pos) out += correctSegment(raw.slice(pos, m.index), edits);
      out += m[0];
      pos = m.index + m[0].length;
    }
    if (pos < raw.length) out += correctSegment(raw.slice(pos), edits);
    return { original: raw, corrected: out, changed: out !== raw && edits.length > 0, edits };
  }

  const api = { correctQuery, PROTECTED_WORDS, TYPO_MAP };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.TinyAutocorrect = api;
})(typeof window !== "undefined" ? window : this);
