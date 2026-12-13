"""
Deterministic country extraction from author affiliations (no LLM).

Rule (registered on OSF, update of 8 Dec 2026):
  country = country of the corresponding author's affiliation.
  - Embase (Ovid RIS): the AD field is the correspondence address.
  - PubMed (MEDLINE): the corresponding author is taken to be the first author whose
    affiliation carries an e-mail address ("Electronic address" / "@"); if none does,
    the first author's first affiliation is used and flagged as provisional.
  - IEEE Xplore exports carry no affiliations: country is filled at full-text stage.
"""

import re

# canonical name -> aliases (matched case-insensitively, whole words)
COUNTRIES = {
    "Afghanistan": [], "Albania": [], "Algeria": [], "Argentina": [], "Armenia": [],
    "Australia": [], "Austria": [], "Azerbaijan": [], "Bahrain": [], "Bangladesh": [],
    "Belarus": [], "Belgium": [], "Benin": [], "Bolivia": [], "Bosnia and Herzegovina": ["Bosnia"],
    "Botswana": [], "Brazil": ["Brasil"], "Brunei": [], "Bulgaria": [], "Burkina Faso": [],
    "Cambodia": [], "Cameroon": [], "Canada": [], "Chile": [],
    "China": ["P.R. China", "PR China", "People's Republic of China", "Peoples R China",
              "P. R. China", "PRC", "Hong Kong", "Hong Kong SAR", "Macau", "Macao"],
    "Colombia": [], "Costa Rica": [], "Croatia": [], "Cuba": [], "Cyprus": [],
    "Czech Republic": ["Czechia"], "Denmark": [], "Dominican Republic": [], "Ecuador": [],
    "Egypt": [], "Estonia": [], "Ethiopia": [], "Finland": [], "France": [],
    "Georgia": [], "Germany": ["Deutschland"], "Ghana": [], "Greece": [], "Guatemala": [],
    "Hungary": [], "Iceland": [], "India": ["IND"], "Indonesia": [], "Iran": ["Islamic Republic of Iran"],
    "Iraq": [], "Ireland": ["Republic of Ireland"], "Israel": [], "Italy": ["Italia"],
    "Jamaica": [], "Japan": [], "Jordan": [], "Kazakhstan": [], "Kenya": [],
    "Kuwait": [], "Kyrgyzstan": ["Kyrgyztan"], "Latvia": [], "Lebanon": [], "Libya": [], "Lithuania": [],
    "Luxembourg": [], "Malawi": [], "Malaysia": [], "Malta": [], "Mexico": ["México"],
    "Moldova": [], "Mongolia": [], "Montenegro": [], "Morocco": [], "Mozambique": [],
    "Myanmar": [], "Nepal": [], "Netherlands": ["The Netherlands", "Holland"],
    "New Zealand": [], "Nicaragua": [], "Nigeria": [], "North Macedonia": ["Macedonia"],
    "Norway": [], "Oman": [], "Pakistan": [], "Palestine": [], "Panama": [], "Paraguay": [],
    "Peru": [], "Philippines": [], "Poland": [], "Portugal": [], "Puerto Rico": [], "Qatar": [],
    "Romania": [], "Russia": ["Russian Federation"], "Rwanda": [], "Saudi Arabia": ["KSA"],
    "Senegal": [], "Serbia": [], "Singapore": [], "Slovakia": ["Slovak Republic"],
    "Slovenia": [], "South Africa": [],
    "South Korea": ["Korea", "Republic of Korea", "Korea, Republic of", "Rep. of Korea", "Korea (South)"],
    "Spain": ["España"], "Sri Lanka": [], "Sudan": [], "Sweden": [], "Switzerland": [],
    "Syria": [], "Taiwan": ["Taiwan, ROC", "Taiwan ROC", "R.O.C."], "Tanzania": [],
    "Thailand": [], "Tunisia": [], "Turkey": ["Türkiye", "Turkiye"], "Uganda": [],
    "Ukraine": [], "United Arab Emirates": ["UAE", "U.A.E."],
    "United Kingdom": ["UK", "U.K.", "England", "Scotland", "Wales", "Northern Ireland", "Great Britain"],
    "United States": ["USA", "U.S.A.", "U.S.A", "US", "U.S.", "United States of America"],
    "Uruguay": [], "Uzbekistan": [], "Venezuela": [], "Vietnam": ["Viet Nam"], "Yemen": [],
    "Zambia": [], "Zimbabwe": [],
}

US_STATES = (
    "Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Hawaii|"
    "Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|"
    "Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|"
    "New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|"
    "South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|"
    "Wisconsin|Wyoming"
)
US_ABBR = ("AL|AK|AZ|AR|CA|CO|CT|DE|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|"
           "NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY|DC")
CN_PLACES = (
    "Beijing|Shanghai|Tianjin|Chongqing|Guangzhou|Shenzhen|Hangzhou|Nanjing|Wuhan|Chengdu|Xi'an|Xian|"
    "Changsha|Hefei|Jinan|Qingdao|Harbin|Shenyang|Dalian|Changchun|Zhengzhou|Kunming|Fuzhou|Xiamen|"
    "Nanchang|Taiyuan|Shijiazhuang|Lanzhou|Guiyang|Nanning|Urumqi|Hohhot|Suzhou|Wenzhou|Ningbo|"
    "Guangdong|Zhejiang|Jiangsu|Sichuan|Hubei|Hunan|Shandong|Henan|Hebei|Fujian|Anhui|Jiangxi|"
    "Shaanxi|Shanxi|Yunnan|Guizhou|Guangxi|Liaoning|Jilin|Heilongjiang|Gansu|Xinjiang|Inner Mongolia"
)
CA_PROV = "Ontario|Quebec|Québec|British Columbia|Alberta|Manitoba|Saskatchewan|Nova Scotia|New Brunswick"
# phrases that contain a country word but are not that country
FALSE_FRIENDS = [r"New South Wales", r"New Mexico", r"Indiana", r"Papua New Guinea",
                 r"Georgia (?:Institute|State|Tech)", r"Jersey", r"US\s+(?:Army|Navy|Air Force)"]

_alias = {}
for canon, al in COUNTRIES.items():
    for name in [canon] + al:
        _alias[name.lower()] = canon
_alias_sorted = sorted(_alias, key=len, reverse=True)
_country_re = re.compile(r"(?<![A-Za-z])(" + "|".join(re.escape(a) for a in _alias_sorted) + r")(?![A-Za-z])",
                         re.IGNORECASE)
_case_sensitive_aliases = {"us", "u.s.", "uk", "u.k.", "prc", "ksa", "uae", "ind"}  # avoid matching words like "us"


def _clean(aff):
    aff = re.sub(r"\S+@\S+", " ", aff)                       # e-mails
    aff = re.sub(r"Electronic address:?", " ", aff, flags=re.I)
    aff = re.sub(r"E-?mail:?", " ", aff, flags=re.I)
    aff = re.sub(r"^\([^)]*\)\s*", "", aff)                    # Embase M1 "(Author)" prefix
    aff = re.sub(r"([a-z])([A-Z][a-z])", r"\1 \2", aff)        # Ovid glues "LondonUnited Kingdom"
    return re.sub(r"\s+", " ", aff).strip(" .;,")


def country_from_affiliation(aff):
    """Return canonical country name or '' if not determinable."""
    if not aff:
        return ""
    a = _clean(aff)
    masked = a
    for ff in FALSE_FRIENDS:
        masked = re.sub(ff, " ", masked, flags=re.I)
    if re.search(r"(?<![A-Za-z])Taiwan(?![A-Za-z])", masked):
        return "Taiwan"
    # 1) last comma/semicolon-separated segment (most affiliations end with the country)
    segs = [x for x in re.split(r"[,;]", masked) if re.sub(r"\b(and)\b|[\s.]", "", x)]
    last = re.sub(r"[\d\-]+|\band\b", " ", segs[-1] if segs else "").strip(" .")
    if last.lower() in _alias and (last.lower() not in _case_sensitive_aliases or last.isupper()):
        return _alias[last.lower()]
    # 2) any country name, last occurrence wins
    hits = [m for m in _country_re.finditer(masked)
            if m.group(1).lower() not in _case_sensitive_aliases or m.group(1).isupper()]
    if hits:
        return _alias[hits[-1].group(1).lower()]
    # 3) sub-national cues
    if re.fullmatch(US_ABBR, last):
        return "United States"
    if re.search(r"\b(" + US_STATES + r")\b", a) or re.search(r"\b(" + US_ABBR + r")\s+\d{5}\b", a):
        return "United States"
    if re.search(r"\b(" + CN_PLACES + r")\b", a):
        return "China"
    if re.search(r"\b(" + CA_PROV + r")\b", a):
        return "Canada"
    return ""


def has_email(aff):
    return bool(re.search(r"@|Electronic address", aff or "", re.I))
