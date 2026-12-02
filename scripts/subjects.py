"""Standard subjects: what links equivalent materials from different sources.

Each resource gets a subject from its name (or from the `subject` field in its YAML, which wins).
Order matters: specific patterns come before general ones. `NEXT` maps a subject to the one studied after it.
Subject names are shown on the site, so they stay in Portuguese.
"""

import re
import unicodedata

SUBJECTS = [
    # Computing, most specific first
    ("Lógica de programação", "Computação", r"logica de programacao|algoritmos e logica|portugol"),
    ("VoIP", "Computação", r"voip|\bsip\b|asterisk|freeswitch|kamailio|opensips|telefonia|webrtc|\brtc\b"),
    (
        "Telecomunicações",
        "Engenharia",
        r"telecomunica|sinais e sistemas|signals and systems|comunicacoes digitais|digital communication|\b5g\b|\blte\b|fibra optica|radiofrequencia",
    ),
    (
        "Redes",
        "Computação",
        r"redes de computadores|computer network|ccna|modelo osi|tcp/ip|\bnetworking|voip|automatizando redes|\bredes\b(?! neurais| eletricas)",
    ),
    ("Bancos de dados", "Computação", r"banco[s]? de dados|database|\bsql\b|modelagem de dados|mysql|postgres|15-445|15-721"),
    ("PLN e LLMs", "Computação", r"linguagem natural|natural language|\bnlp\b|cs224n|\bllms?\b|language model"),
    (
        "Deep learning",
        "Computação",
        r"deep learning|redes neurais|neural network|cs230|cs231|11-785|visao computacional|computer vision|processamento de imagens",
    ),
    (
        "Machine learning",
        "Computação",
        r"machine learning|aprendizado de maquina|aprendizagem de maquina|cs229|statistical learning|reconhecimento de padroes|10-601|cs ?4780|cs ?189|learning from data",
    ),
    ("Inteligência artificial", "Computação", r"inteligencia artificial|artificial intelligence|\bai\b|6\.034|cs221|cs188|cs50ai"),
    ("Ciência de dados", "Computação", r"ciencia de dados|data science|pandas|matplotlib|data 8|data 100|analise de dados"),
    ("Segurança", "Computação", r"seguranca da informacao|cyber|ciberseguranca|criptografia|hacking|pentest|\bctf\b|security"),
    (
        "Engenharia de software",
        "Computação",
        r"engenharia de software|software engineering|clean architecture|clean code|design patterns|system design|projeto de sistemas|arquitetura de software",
    ),
    ("Sistemas operacionais", "Computação", r"sistemas operacionais|operating systems"),
    (
        "Arquitetura de computadores",
        "Computação",
        r"arquitetura de computadores|computer architecture|computer systems|15-213|cs ?61c|organizacao de computadores|nand",
    ),
    ("Compiladores", "Computação", r"compiladores|compilers"),
    ("Teoria da computação", "Computação", r"linguagens formais|automatos|teoria da computacao|theory of computation|18\.404"),
    ("Sistemas distribuídos", "Computação", r"sistemas distribuidos|distributed systems|6\.824|6\.5840"),
    ("Estruturas de dados", "Computação", r"estruturas? de dados|data structures|mc202|cs ?61b"),
    (
        "Algoritmos",
        "Computação",
        r"analise de algoritmos|projeto e analise|design and analysis of algorithms|introduction to algorithms|advanced algorithms|analise e sintese de algoritmos|6\.006|6\.046|\balgorithms\b|\balgoritmos\b",
    ),
    ("Computação gráfica", "Computação", r"computacao grafica|computer graphics|opengl|\bgraficos 3d"),
    ("Computação quântica", "Computação", r"computacao quantica|quantum computing"),
    ("DevOps", "Computação", r"docker|kubernetes|devops|vagrant|ci/cd|terraform|ansible|cloud"),
    ("Sistemas embarcados", "Engenharia", r"embarcad|arduino|raspberry|avr\b|fpga|freertos|microcontrolad|iot\b|lorawan|mqtt"),
    ("Linux", "Computação", r"linux|\bshell\b|\bbash\b|terminal|command line|lpic|servidores|missing semester"),
    ("Git", "Computação", r"\bgit\b|github"),
    (
        "Desenvolvimento web",
        "Computação",
        r"html|\bcss\b|desenvolvimento web|web development|web programming|wordpress|\bphp\b|django|flask|fastapi|javascript|ecmascript|\bnode\b|typescript|react",
    ),
    ("Python", "Computação", r"python"),
    ("C", "Computação", r"linguagem c\b|programacao em c\b|\bem c\b|gnu c|curso de c\b|linguagem de programacao c\b"),
    ("Java", "Computação", r"\bjava\b"),
    (
        "Programação",
        "Computação",
        r"introducao a programacao|introduction to programming|programacao de computadores|introduction to computer science|ciencia da computacao|cs50x?\b|cc50|6\.0001|inf01040|programming|programacao|rust|\blua\b|scratch",
    ),
    # Mathematics
    ("Pré-cálculo", "Matemática", r"pre-?calculo|precalculus|fundamentos de matematica"),
    (
        "Cálculo I",
        "Matemática",
        r"calculo (i|1)\b|calculo diferencial e integral (i|1)\b|single variable calculus|18\.01|funcoes de uma variavel|calculo infinitesimal (i|1)\b|essence of calculus|^calculo$",
    ),
    ("Cálculo II", "Matemática", r"calculo (ii|2)\b|varias variaveis|multivariable|18\.02"),
    ("Cálculo III", "Matemática", r"calculo (iii|3)\b|calculo vetorial|vector calculus"),
    ("Equações diferenciais", "Matemática", r"equacoes diferenciais|differential equations|18\.03|\bedo\b|\bedp\b"),
    ("Álgebra linear", "Matemática", r"algebra linear|linear algebra|18\.06|matrix methods|geometria analitica"),
    (
        "Álgebra abstrata",
        "Matemática",
        r"algebra abstrata|abstract algebra|estruturas algebricas|teoria de aneis|aneis\b|teoria de corpos|teoria dos grupos|group theory",
    ),
    ("Topologia", "Matemática", r"topologia|topology"),
    ("Análise complexa", "Matemática", r"analise complexa|variavel complexa|complex analysis"),
    ("Teoria dos números", "Matemática", r"teoria dos numeros|number theory"),
    ("Análise real", "Matemática", r"analise real|real analysis|18\.100|analise matematica"),
    (
        "Estatística",
        "Matemática",
        r"probabilidade|(?<!mecanica )estatistica|\bstatistic(?!al mechanics)|probability|stat 110|6\.041|18\.650|inferencia",
    ),
    ("Matemática discreta", "Matemática", r"matematica discreta|discrete math|6\.042|combinatoria|teoria dos grafos|graph theory"),
    ("Cálculo numérico", "Matemática", r"calculo numerico|metodos numericos|numerical"),
    # Physics
    ("Mecânica quântica", "Física", r"quantica|quantum"),
    ("Eletromagnetismo", "Física", r"fisica (iii|3)\b|fisica geral (iii|3)\b|eletromagnet|electricity and magnetism|electromagnet|8\.02"),
    ("Física moderna", "Física", r"fisica (iv|4)\b|fisica geral (iv|4)\b|optica|fisica moderna|relatividade"),
    ("Ondas e calor", "Física", r"fisica (ii|2)\b|fisica geral (ii|2)\b|vibrations and waves|8\.03|mecanica dos fluidos"),
    ("Mecânica", "Física", r"fisica (i|1)\b|fisica geral (i|1)\b|mecanica classica|classical mechanics|8\.01|^fisica$|fisica basica"),
    ("Termodinâmica", "Engenharia", r"termodinamica|thermodynamics"),
    ("Mecânica dos fluidos", "Engenharia", r"mecanica dos fluidos|fluid mechanics|fluid dynamics|fenomenos de transporte"),
    (
        "Circuitos elétricos",
        "Engenharia",
        r"circuitos? eletric|electrical circuits|electric circuits|electronic circuits|eletronica analogica|analog electronic",
    ),
    ("Otimização", "Matemática", r"otimizacao|optimi[sz]ation|pesquisa operacional|operations research"),
    # Chemistry and biology
    ("Química geral", "Química", r"quimica geral|general chemistry|5\.111|3\.091|^quimica$"),
    ("Química orgânica", "Química", r"organica|organic chem"),
    ("Físico-química", "Química", r"fisico-?quimica|physical chemistry|eletroquimica"),
    ("Bioquímica", "Biologia", r"bioquimica|biochem"),
    ("Genética", "Biologia", r"genetica|biologia molecular|genetics"),
    ("Ecologia", "Biologia", r"ecologia|ecology"),
    ("Zoologia", "Biologia", r"zoologia"),
    ("Botânica", "Biologia", r"botanica|vegetal"),
    ("Biologia celular", "Biologia", r"biologia (geral|celular)|introductory biology|7\.01|^biologia$"),
    ("Microbiologia", "Biologia", r"microbiologia|microbiology"),
    # Health
    ("Anatomia", "Saúde", r"anatomia|anatomy|anatome"),
    ("Histologia", "Saúde", r"histologia|histology"),
    ("Fisiologia", "Saúde", r"fisiologia|physiology"),
    ("Imunologia", "Saúde", r"imunologia|immunology"),
    ("Patologia", "Saúde", r"patologia|pathology"),
    ("Farmacologia", "Saúde", r"farmacologia|pharmacology"),
    ("Epidemiologia", "Saúde", r"epidemiologia|epidemiology|inferencia causal"),
    # Economics, business and law
    ("Microeconomia", "Economia", r"microeconomia|microeconomics|14\.01"),
    ("Macroeconomia", "Economia", r"macroeconomia|macroeconomics|14\.02"),
    ("Economia monetária", "Economia", r"monetaria|financ|15\.401"),
    ("Introdução à economia", "Economia", r"introducao a economia|principios de economia|economia\b|economics|metodologia da economia"),
    ("Administração", "Administração", r"administracao|gestao|logistica|cadeia de suprimento|marketing|contabilidade|producao"),
    ("Direito constitucional", "Direito", r"constitucional"),
    ("Direito penal", "Direito", r"penal"),
    ("Direito civil", "Direito", r"direito civil"),
    ("Direito administrativo", "Direito", r"administrativo"),
    ("Introdução ao direito", "Direito", r"introducao ao (estudo do )?direito|teoria geral do direito|filosofia do direito"),
    # Humanities and education
    ("Filosofia", "Humanidades", r"filosofia|philosophy|etica|ethics|justice"),
    ("História", "Humanidades", r"historia|history"),
    ("Sociologia", "Humanidades", r"sociologia|ciencia politica|political|democracia"),
    ("Psicologia", "Humanidades", r"psicologia|psychology"),
    ("Libras", "Humanidades", r"libras"),
    ("Inglês", "Humanidades", r"ingles|english"),
    ("Leitura e escrita", "Humanidades", r"leitura|escrita|producao de texto|lingua portuguesa"),
    ("Técnicas de estudo", "Educação", r"como estudar|aprendendo a aprender|tecnicas de estudo|learning how to learn"),
    ("Metodologia científica", "Multidisciplinar", r"metodologia (da pesquisa|cientifica)|research methods"),
    ("Didática", "Educação", r"pedagogia|didatica|educacao"),
    ("Eletrônica", "Engenharia", r"circuitos|eletronica|electronics|6\.002"),
    ("Controle e automação", "Engenharia", r"controle|automacao|control systems"),
    ("Resistência dos materiais", "Engenharia", r"resistencia dos materiais|estruturas|mecanica dos solidos"),
    ("Telecomunicações", "Engenharia", r"telecomunica|sinais e sistemas|signals"),
]
# course numbers (18.01, 6.006, 14.02) must not match inside dates such as 2018.01
_RX = [(a, ar, re.compile(re.sub(r"(?<![\w\\])(\d+\\\.\d+)", r"(?<![\\d.])\1", rx))) for a, ar, rx in SUBJECTS]

NEXT = {
    "Pré-cálculo": "Cálculo I",
    "Cálculo I": "Cálculo II",
    "Cálculo II": "Equações diferenciais",
    "Equações diferenciais": "Cálculo numérico",
    "Mecânica": "Ondas e calor",
    "Ondas e calor": "Eletromagnetismo",
    "Eletromagnetismo": "Física moderna",
    "Física moderna": "Mecânica quântica",
    "Lógica de programação": "Programação",
    "Programação": "Python",
    "Python": "Estruturas de dados",
    "C": "Estruturas de dados",
    "Estruturas de dados": "Algoritmos",
    "Algoritmos": "Teoria da computação",
    "Estatística": "Machine learning",
    "Machine learning": "Deep learning",
    "Deep learning": "PLN e LLMs",
    "Ciência de dados": "Machine learning",
    "Redes": "VoIP",
    "VoIP": "Telecomunicações",
    "Arquitetura de computadores": "Sistemas operacionais",
    "Sistemas operacionais": "Sistemas distribuídos",
    "Linux": "DevOps",
    "Álgebra linear": "Álgebra abstrata",
    "Análise real": "Topologia",
    "Química geral": "Físico-química",
    "Biologia celular": "Bioquímica",
    "Bioquímica": "Genética",
    "Anatomia": "Fisiologia",
    "Fisiologia": "Patologia",
    "Introdução à economia": "Microeconomia",
    "Microeconomia": "Macroeconomia",
    "Macroeconomia": "Economia monetária",
    "Introdução ao direito": "Direito constitucional",
}


def norm(s):
    return unicodedata.normalize("NFD", s or "").encode("ascii", "ignore").decode().lower()


# math subjects also count for the areas that use them ("Cálculo I" in a computing course is Cálculo I)
MATH_USERS = ("Computação", "Engenharia", "Física", "Química")


def subject_of(name, area=None):
    n = norm(name)
    for subject, subject_area, rx in _RX:
        if rx.search(n) and (
            area in (None, "", "Multidisciplinar")
            or subject_area in (area, "Engenharia")
            or (subject_area == "Matemática" and area in MATH_USERS)
        ):
            return subject
    return ""
