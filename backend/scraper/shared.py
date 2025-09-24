from enum import Enum

class WebsiteOption(str, Enum):
    ALL = "all"
    GOOGLE_SCHOLAR = "google_scholar"
    MINISTRY_PORTS = "ministry_ports"
    MINISTRY_SHIPPING = "ministry_shipping"
    MINISTRY_HIGHWAYS = "ministry_highways"
    MINISTRY_AVIATION = "ministry_aviation"
    MINISTRY_ELECTRONICS = "ministry_electronics"
    MINISTRY_COMMERCE = "ministry_commerce"
    MINISTRY_HEALTH = "ministry_health"
    MOSPI = "mospi"
    IMF = "imf"
    WORLD_BANK = "world_bank"
    WITS = "wits"
    YOUTUBE = "youtube"
    NEWS_SITES = "news_sites"
    GOVERNMENT_SITES = "government_sites"
    ACADEMIC_SITES = "academic_sites"

ENHANCED_WEBSITE_CONFIGS = {
    WebsiteOption.GOOGLE_SCHOLAR: {
        "name": "Google Scholar",
        "urls": [
            "https://scholar.google.com/"
        ],
        "search_patterns": [
            "https://scholar.google.com/scholar?q={keyword}",
            "https://scholar.google.com/scholar?as_q={keyword}&as_sdt=0%2C5"
        ],
        "direct_data_urls": [
            "https://scholar.google.com/scholar?q=denmark+export+statistics",
            "https://scholar.google.com/scholar?q=denmark+trade+data"
        ]
    },
    WebsiteOption.WORLD_BANK: {
        "name": "World Bank",
        "urls": [
            "https://www.worldbank.org/",
            "https://data.worldbank.org/",
            "https://openknowledge.worldbank.org/"
        ],
        "search_patterns": [
            "https://www.worldbank.org/en/search?q={keyword}",
            "https://data.worldbank.org/indicator?q={keyword}",
            "https://openknowledge.worldbank.org/discover?query={keyword}"
        ],
        "direct_data_urls": [
            "https://data.worldbank.org/country/denmark",
            "https://data.worldbank.org/indicator/NE.EXP.GNFS.ZS",
            "https://data.worldbank.org/indicator/NE.TRD.GNFS.ZS"
        ]
    },
    WebsiteOption.WITS: {
        "name": "World Integrated Trade Solution",
        "urls": [
            "https://wits.worldbank.org/",
            "https://wits.worldbank.org/countrystats.aspx"
        ],
        "search_patterns": [
            "https://wits.worldbank.org/search?q={keyword}",
            "https://wits.worldbank.org/countrystats.aspx?lang=en"
        ],
        "direct_data_urls": [
            "https://wits.worldbank.org/countrystats.aspx?lang=en&country=DNK",
            "https://wits.worldbank.org/CountryProfile/en/DNK"
        ]
    },
    WebsiteOption.IMF: {
        "name": "International Monetary Fund",
        "urls": [
            "https://www.imf.org/",
            "https://data.imf.org/"
        ],
        "search_patterns": [
            "https://www.imf.org/en/Search#q={keyword}&sort=relevancy",
            "https://data.imf.org/?sk=search&q={keyword}"
        ],
        "direct_data_urls": [
            "https://www.imf.org/en/Countries/DNK",
            "https://data.imf.org/regular.aspx?key=61013712"
        ]
    },
    WebsiteOption.MOSPI: {
        "name": "MOSPI",
        "urls": ["https://www.mospi.gov.in/"],
        "search_patterns": ["https://www.mospi.gov.in/search/{keyword}"],
        "direct_data_urls": []
    }
} 

KEYWORD_CONTEXT_MAP = {
    "maitri": "related to ministry of shipping, waterways and ports",
    "sagarmala": "related to ministry of ports, shipping and waterways",
    "bharatmala": "related to ministry of road transport and highways",
    "udaan": "related to ministry of civil aviation",
    "samudrayaan": "related to ministry of earth sciences",
    "make in india": "related to ministry of commerce and industry",
    "startup india": "related to ministry of commerce and industry",
    "skill india": "related to ministry of skill development and entrepreneurship",
    "digital india": "related to ministry of electronics and IT",
}

MINISTRY_KEYWORDS = {
    "ministry of shipping, waterways and ports": [
        "shipping", "port", "waterway", "sagarmala", "maitri", "sagarmanthan", "sagar manthan"
    ],
    "ministry of road transport and highways": [
        "road", "highway", "bharatmala", "transport", "nhai", "road safety"
    ],
    "ministry of civil aviation": [
        "aviation", "udaan", "airport", "flight", "airways"
    ],
    "ministry of electronics and IT": [
        "digital", "it", "technology", "digital india", "computer", "cybersecurity"
    ],
    "ministry of commerce and industry": [
        "commerce", "industry", "make in india", "startup", "startup india", "export","wits"
    ],
    "ministry of health and family welfare": [
        "health", "medical", "hospital", "ayushman bharat", "vaccine"
    ],
}

GENERIC_MINISTRY_TERMS = [
    "scheme", "initiative", "program", "policy",
    "government", "ministry", "department", "govt", "yojana"
]

DEFAULT_GENERIC_CONTEXT = "Indian government"

MINISTRY_SITE_MAP = {
    "ministry of shipping, waterways and ports": [WebsiteOption.MINISTRY_PORTS],
    "ministry of road transport and highways": [WebsiteOption.MINISTRY_HIGHWAYS],
    "ministry of civil aviation": [WebsiteOption.MINISTRY_AVIATION],
    "ministry of electronics and IT": [WebsiteOption.MINISTRY_ELECTRONICS],
    "ministry of commerce and industry": [WebsiteOption.MINISTRY_COMMERCE],
    "ministry of health and family welfare": [WebsiteOption.MINISTRY_HEALTH],
}

PRIORITY_DOMAINS = [
    "wits.worldbank.org",
    "mospi.gov.in",
    "imf.org",
    "worldbank.org",
    "gov.in",
    "mohfw.gov.in",
    "morth.nic.in",
    "civilaviation.gov.in",
    "meity.gov.in",
    # Add more as needed
]

SITE_DOMAIN_MAP = {
    WebsiteOption.WITS: "wits.worldbank.org",
    WebsiteOption.MOSPI: "mospi.gov.in",
    WebsiteOption.IMF: "imf.org",
    WebsiteOption.WORLD_BANK: "worldbank.org",
    WebsiteOption.MINISTRY_HEALTH: "mohfw.gov.in",
    WebsiteOption.MINISTRY_HIGHWAYS: "morth.nic.in",
    WebsiteOption.MINISTRY_AVIATION: "civilaviation.gov.in",
    WebsiteOption.MINISTRY_ELECTRONICS: "meity.gov.in",
    # Add more as needed
}

DOMAIN_WEIGHTS = {
    "wits.worldbank.org": 100,
    "mospi.gov.in": 90,
    "imf.org": 80,
    "worldbank.org": 70,
    "gov.in": 60,
    "wikipedia.org": 10,
    # Add more as needed
}

KEYWORD_DOMAIN_MAP = {
    "export": "wits.worldbank.org",
    "trade": "wits.worldbank.org",
    "mospi": "mospi.gov.in",
    "statistics": "mospi.gov.in",
    "imf": "imf.org",
    "world bank": "worldbank.org",
    "health": "mohfw.gov.in",
    "road": "morth.nic.in",
    "aviation": "civilaviation.gov.in",
    "digital": "meity.gov.in",
    # Add more as needed
}

DOMAIN_LOGO_MAP = {
    "wits.worldbank.org": "https://wits.worldbank.org/images/wits_logo.png",
    "worldbank.org": "https://www.worldbank.org/content/dam/wbr/logo/wb-logo-blue.svg",
    "mospi.gov.in": "https://mospi.gov.in/sites/default/files/favicon.ico",
    "imf.org": "https://www.imf.org/etc/designs/imf/favicon.ico",
    "mohfw.gov.in": "https://www.mohfw.gov.in/sites/default/files/favicon_0.ico",
    "morth.nic.in": "https://morth.nic.in/sites/default/files/favicon.ico",
    "civilaviation.gov.in": "https://civilaviation.gov.in/sites/all/themes/cad_gov_in/favicon.ico",
    "meity.gov.in": "https://www.meity.gov.in/sites/all/themes/meity/favicon.ico",
}