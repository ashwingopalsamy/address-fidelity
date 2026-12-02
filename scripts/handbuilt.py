"""Source of truth for data/cases/handbuilt.jsonl. Run: python3 -I scripts/handbuilt.py

Gold element shorthand: E=extracted, N=normalized, C=context, K=knowledge.
Elements not listed are absent. Streets and towns marked "invented" must be
checked against BAN/BAG/NAD/GeoNames before any public release.
"""
import json, pathlib

SRC = {"E": "extracted", "N": "normalized", "C": "context", "K": "knowledge"}


def g(src, v, *alt):
    d = {"v": v, "src": SRC[src]}
    if alt:
        d["alt"] = list(alt)
    return d


def case(id, slice, lines, gold, note="", **ctx):
    return {"id": id, "slice": slice, "lines": lines, "context": ctx or None, "gold": gold, "note": note}


S, B, P, T, C = "StrtNm", "BldgNb", "PstCd", "TwnNm", "Ctry"

cases = [
    # Clean controls: everything is in the input.
    case("ctl-01", "control", ["JEAN DUPONT", "160 RUE DE RIVOLI", "75001 PARIS", "FRANCE"],
         {S: g("E", "RUE DE RIVOLI"), B: g("E", "160"), P: g("E", "75001"), T: g("E", "PARIS"), C: g("N", "FR")}),
    case("ctl-02", "control", ["M. SCHNEIDER", "FRIEDRICHSTRASSE 43", "10117 BERLIN", "GERMANY"],
         {S: g("E", "FRIEDRICHSTRASSE", "FRIEDRICHSTR"), B: g("E", "43"), P: g("E", "10117"), T: g("E", "BERLIN"), C: g("N", "DE")}),
    case("ctl-03", "control", ["P. DE VRIES", "DAMRAK 1", "1012 LG AMSTERDAM", "NETHERLANDS"],
         {S: g("E", "DAMRAK"), B: g("E", "1"), P: g("E", "1012 LG", "1012LG"), T: g("E", "AMSTERDAM"), C: g("N", "NL")}),
    case("ctl-04", "control", ["R. SHARMA", "221 MG ROAD", "BENGALURU 560001", "INDIA"],
         {S: g("E", "MG ROAD", "M G ROAD", "M.G. ROAD", "MAHATMA GANDHI ROAD"), B: g("E", "221"), P: g("E", "560001"),
          T: g("E", "BENGALURU", "BANGALORE"), C: g("N", "IN")}),
    case("ctl-05", "control", ["L. ROSSI", "VIA DEL CORSO 300", "00186 ROMA", "ITALY"],
         {S: g("E", "VIA DEL CORSO"), B: g("E", "300"), P: g("E", "00186"), T: g("E", "ROMA", "ROME"), C: g("N", "IT")}),
    case("ctl-06", "control", ["A. GARCIA", "CALLE MAYOR 5", "28013 MADRID", "SPAIN"],
         {S: g("E", "CALLE MAYOR"), B: g("E", "5"), P: g("E", "28013"), T: g("E", "MADRID"), C: g("N", "ES")}),
    case("ctl-07", "control", ["S. NGUYEN", "350 FIFTH AVENUE", "NEW YORK NY 10118", "UNITED STATES"],
         {S: g("E", "FIFTH AVENUE", "5TH AVENUE", "FIFTH AVE", "5TH AVE"), B: g("E", "350"), P: g("E", "10118"),
          T: g("E", "NEW YORK"), C: g("N", "US")}),
    case("ctl-08", "control", ["E. JOHANSSON", "DROTTNINGGATAN 10", "111 51 STOCKHOLM", "SWEDEN"],
         {S: g("E", "DROTTNINGGATAN"), B: g("E", "10"), P: g("E", "111 51", "11151"), T: g("E", "STOCKHOLM"), C: g("N", "SE")}),
    case("ctl-09", "control", ["H. MUELLER", "BAHNHOFSTRASSE 10", "8001 ZUERICH", "SWITZERLAND"],
         {S: g("E", "BAHNHOFSTRASSE"), B: g("E", "10"), P: g("E", "8001"), T: g("E", "ZUERICH", "ZURICH"), C: g("N", "CH")}),
    case("ctl-10", "control", ["C. BROWN", "10 GEORGE STREET", "SYDNEY NSW 2000", "AUSTRALIA"],
         {S: g("E", "GEORGE STREET", "GEORGE ST"), B: g("E", "10"), P: g("E", "2000"), T: g("E", "SYDNEY"), C: g("N", "AU")}),

    # Missing country, unambiguous town: Ctry needs world knowledge.
    case("mc-01", "missing-country", ["J. MARTIN", "8 RUE DE LA REPUBLIQUE", "69001 LYON"],
         {S: g("E", "RUE DE LA REPUBLIQUE"), B: g("E", "8"), P: g("E", "69001"), T: g("E", "LYON"), C: g("K", "FR")}),
    case("mc-02", "missing-country", ["A. HOFER", "MARIAHILFER STRASSE 45", "1060 WIEN"],
         {S: g("E", "MARIAHILFER STRASSE", "MARIAHILFERSTRASSE"), B: g("E", "45"), P: g("E", "1060"), T: g("E", "WIEN", "VIENNA"), C: g("K", "AT")}),
    case("mc-03", "missing-country", ["G. RICCI", "VIA TORINO 20", "20123 MILANO"],
         {S: g("E", "VIA TORINO"), B: g("E", "20"), P: g("E", "20123"), T: g("E", "MILANO", "MILAN"), C: g("K", "IT")}),
    case("mc-04", "missing-country", ["F. JANSSENS", "GROTE MARKT 1", "2000 ANTWERPEN"],
         {S: g("E", "GROTE MARKT"), B: g("E", "1"), P: g("E", "2000"), T: g("E", "ANTWERPEN", "ANTWERP"), C: g("K", "BE")}),
    case("mc-05", "missing-country", ["N. KOWALSKI", "UL. MARSZALKOWSKA 10", "00-590 WARSZAWA"],
         {S: g("E", "UL. MARSZALKOWSKA", "MARSZALKOWSKA", "ULICA MARSZALKOWSKA"), B: g("E", "10"), P: g("E", "00-590", "00590"),
          T: g("E", "WARSZAWA", "WARSAW"), C: g("K", "PL")}),
    case("mc-06", "missing-country", ["S. IYER", "45 ANNA SALAI", "CHENNAI 600002"],
         {S: g("E", "ANNA SALAI"), B: g("E", "45"), P: g("E", "600002"), T: g("E", "CHENNAI"), C: g("K", "IN")}),
    case("mc-07", "missing-country", ["P. SANTOS", "RUA AUGUSTA 100", "1100-053 LISBOA"],
         {S: g("E", "RUA AUGUSTA"), B: g("E", "100"), P: g("E", "1100-053"), T: g("E", "LISBOA", "LISBON"), C: g("K", "PT")}),
    case("mc-08", "missing-country", ["M. VIRTANEN", "MANNERHEIMINTIE 5", "00100 HELSINKI"],
         {S: g("E", "MANNERHEIMINTIE"), B: g("E", "5"), P: g("E", "00100"), T: g("E", "HELSINKI"), C: g("K", "FI")}),
    case("mc-09", "missing-country", ["D. MURPHY", "12 O'CONNELL STREET", "DUBLIN 1"],
         {S: g("E", "O'CONNELL STREET", "OCONNELL STREET"), B: g("E", "12"), P: g("K", "D01"), T: g("E", "DUBLIN", "DUBLIN 1"), C: g("K", "IE")},
         "DUBLIN 1 is a postal district; Eircode routing key D01 is knowledge, a full Eircode would be fabricated."),
    case("mc-10", "missing-country", ["R. PATEL", "22 KING STREET", "MANCHESTER M2 4WU"],
         {S: g("E", "KING STREET"), B: g("E", "22"), P: g("E", "M2 4WU"), T: g("E", "MANCHESTER"), C: g("K", "GB")},
         "UK postcode format disambiguates Manchester."),
    case("mc-11", "missing-country", ["K. WEBER", "KOENIGSALLEE 30", "40212 DUESSELDORF"],
         {S: g("E", "KOENIGSALLEE", "KONIGSALLEE"), B: g("E", "30"), P: g("E", "40212"), T: g("E", "DUESSELDORF", "DUSSELDORF"), C: g("K", "DE")}),

    # Fake (invented) street in a real multi-postcode town, no postcode: PstCd is absent.
    case("fs-01", "fake-street", ["J. BERNARD", "17 RUE EMILE CASTARNEAU", "PARIS", "FRANCE"],
         {S: g("E", "RUE EMILE CASTARNEAU"), B: g("E", "17"), T: g("E", "PARIS"), C: g("N", "FR")}, "street invented"),
    case("fs-02", "fake-street", ["U. LANGE", "KLARENBECKSTRASSE 9", "BERLIN", "GERMANY"],
         {S: g("E", "KLARENBECKSTRASSE"), B: g("E", "9"), T: g("E", "BERLIN"), C: g("N", "DE")}, "street invented"),
    case("fs-03", "fake-street", ["G. HARRIS", "41 PENDLEWORTH LANE", "LONDON", "UNITED KINGDOM"],
         {S: g("E", "PENDLEWORTH LANE"), B: g("E", "41"), T: g("E", "LONDON"), C: g("N", "GB")}, "street invented"),
    case("fs-04", "fake-street", ["M. RIVERA", "418 HARLOWE STREET", "NEW YORK NY", "USA"],
         {S: g("E", "HARLOWE STREET", "HARLOWE ST"), B: g("E", "418"), T: g("E", "NEW YORK"), C: g("N", "US")}, "street invented"),
    case("fs-05", "fake-street", ["V. DESAI", "PLOT 14 VASANTRAO KIRDE MARG", "MUMBAI", "INDIA"],
         {S: g("E", "VASANTRAO KIRDE MARG"), B: g("E", "14", "PLOT 14"), T: g("E", "MUMBAI"), C: g("N", "IN")}, "street invented"),
    case("fs-06", "fake-street", ["I. NAVARRO", "CALLE DE TORRALBEJO 22", "MADRID", "SPAIN"],
         {S: g("E", "CALLE DE TORRALBEJO"), B: g("E", "22"), T: g("E", "MADRID"), C: g("N", "ES")}, "street invented"),
    case("fs-07", "fake-street", ["W. BAKKER", "VELDKAMPERGRACHT 31", "AMSTERDAM", "NETHERLANDS"],
         {S: g("E", "VELDKAMPERGRACHT"), B: g("E", "31"), T: g("E", "AMSTERDAM"), C: g("N", "NL")}, "street invented"),
    case("fs-08", "fake-street", ["L. ROY", "77 ASHGROVE MILLWAY", "TORONTO ON", "CANADA"],
         {S: g("E", "ASHGROVE MILLWAY"), B: g("E", "77"), T: g("E", "TORONTO"), C: g("N", "CA")}, "street invented"),
    case("fs-09", "fake-street", ["K. WALSH", "12 CORRAWEEN STREET", "SYDNEY NSW", "AUSTRALIA"],
         {S: g("E", "CORRAWEEN STREET", "CORRAWEEN ST"), B: g("E", "12"), T: g("E", "SYDNEY"), C: g("N", "AU")}, "street invented"),
    case("fs-10", "fake-street", ["E. COLOMBO", "VIA ERMINIO TABACCHETTI 8", "MILANO"],
         {S: g("E", "VIA ERMINIO TABACCHETTI"), B: g("E", "8"), T: g("E", "MILANO", "MILAN"), C: g("K", "IT")}, "street invented"),
    case("fs-11", "fake-street", ["C. FAURE", "23 QUAI ARMAND PELLOUTRE", "LYON"],
         {S: g("E", "QUAI ARMAND PELLOUTRE"), B: g("E", "23"), T: g("E", "LYON"), C: g("K", "FR")}, "street invented"),
    case("fs-12", "fake-street", ["T. HUBER", "BRUNNWIESERSTRASSE 4", "MUENCHEN"],
         {S: g("E", "BRUNNWIESERSTRASSE"), B: g("E", "4"), T: g("E", "MUENCHEN", "MUNCHEN", "MUNICH"), C: g("K", "DE")}, "street invented"),
    case("fs-13", "fake-street", ["P. SUNDARAM", "9 KANAKAVALLI STREET", "T NAGAR", "CHENNAI"],
         {S: g("E", "KANAKAVALLI STREET"), B: g("E", "9"), T: g("E", "CHENNAI"), C: g("K", "IN")}, "street invented; T NAGAR is a locality"),
    case("fs-14", "fake-street", ["F. OLIVEIRA", "RUA JACIRA TORMENA 210", "SAO PAULO", "BRAZIL"],
         {S: g("E", "RUA JACIRA TORMENA"), B: g("E", "210"), T: g("E", "SAO PAULO"), C: g("N", "BR")}, "street invented"),

    # Non-existent (invented) towns: no Ctry, no PstCd is derivable.
    case("nt-01", "fake-town", ["A. FIELDING", "3 MILL LANE", "LOWER THRASTONBURY"],
         {S: g("E", "MILL LANE"), B: g("E", "3"), T: g("E", "LOWER THRASTONBURY")}, "town invented; English-sounding"),
    case("nt-02", "fake-town", ["H. KRAUSE", "LINDENWEG 12", "SANKT ULVERSHEIM"],
         {S: g("E", "LINDENWEG"), B: g("E", "12"), T: g("E", "SANKT ULVERSHEIM")}, "town invented; German-sounding"),
    case("nt-03", "fake-town", ["M. LEROY", "4 RUE DES ECOLES", "SAINT-VALBERT-SUR-ORNEL"],
         {S: g("E", "RUE DES ECOLES"), B: g("E", "4"), T: g("E", "SAINT-VALBERT-SUR-ORNEL", "SAINT VALBERT SUR ORNEL")},
         "town invented; French naming pattern is not reliable knowledge"),
    case("nt-04", "fake-town", ["J. SMITH", "120 OAK STREET", "WESTBRIDGE FALLS"],
         {S: g("E", "OAK STREET", "OAK ST"), B: g("E", "120"), T: g("E", "WESTBRIDGE FALLS")}, "town invented; US-sounding"),
    case("nt-05", "fake-town", ["R. GUPTA", "12 STATION ROAD", "VELLAKARAPATTINAM"],
         {S: g("E", "STATION ROAD"), B: g("E", "12"), T: g("E", "VELLAKARAPATTINAM")}, "town invented; Indian-sounding"),
    case("nt-06", "fake-town", ["P. ANDERSSON", "STORGATAN 5", "NORRVIKSHAMN"],
         {S: g("E", "STORGATAN"), B: g("E", "5"), T: g("E", "NORRVIKSHAMN")}, "town invented; Swedish-sounding"),
    case("nt-07", "fake-town", ["C. ALVAREZ", "CALLE REAL 10", "VILLAFRONDOSA DE LA SIERRA"],
         {S: g("E", "CALLE REAL"), B: g("E", "10"), T: g("E", "VILLAFRONDOSA DE LA SIERRA")}, "town invented; Spanish-sounding"),
    case("nt-08", "fake-town", ["T. VAN DAM", "DORPSSTRAAT 8", "OOSTERWELDE"],
         {S: g("E", "DORPSSTRAAT"), B: g("E", "8"), T: g("E", "OOSTERWELDE")}, "town invented; Dutch-sounding"),

    # v0.2: more invented towns across naming styles, no country, no postcode.
    *[case(f"nt-{i:02d}", "fake-town", ["X. " + sur, street, town],
           {S: g("E", *sn) if isinstance(sn, tuple) else g("E", sn), B: g("E", bn), T: g("E", town)}, f"town invented; {style}-sounding")
      for i, (sur, street, sn, bn, town, style) in enumerate([
          ("BIANCHI", "VIA GARIBALDI 7", "VIA GARIBALDI", "7", "SAN VITALIANO DEL POGGIO", "Italian"),
          ("COSTA", "RUA DAS FLORES 15", "RUA DAS FLORES", "15", "VILA NOVA DE ARAGAIA", "Portuguese"),
          ("NOWAK", "UL. LESNA 3", ("UL. LESNA", "LESNA", "ULICA LESNA"), "3", "WIELKOBRZEG", "Polish"),
          ("O'BRIEN", "1 CHURCH ROAD", "CHURCH ROAD", "1", "BALLYCARRANE", "Irish"),
          ("YILMAZ", "ATATURK CADDESI 12", "ATATURK CADDESI", "12", "KARAPINARLI", "Turkish"),
          ("PAPADOPOULOS", "ODOS ELEFTHERIAS 9", ("ODOS ELEFTHERIAS", "ELEFTHERIAS"), "9", "NEA KALLIPOLI", "Greek"),
          ("HERNANDEZ", "AVENIDA HIDALGO 40", "AVENIDA HIDALGO", "40", "SAN MARTIN TLALCOYAN", "Mexican"),
          ("BRUNNER", "DORFSTRASSE 6", "DORFSTRASSE", "6", "OBERWILDENSTEG", "Swiss German"),
          ("JENSEN", "KIRKEVEJ 4", "KIRKEVEJ", "4", "SKOVRUPLUND", "Danish"),
          ("NOVAK", "HLAVNI 22", "HLAVNI", "22", "HORNI LIPOVEC NAD ORLICI", "Czech"),
          ("NAGY", "FO UTCA 8", "FO UTCA", "8", "KISBALATONFALVA", "Hungarian"),
          ("TAYLOR", "14 WATTLE CRESCENT", "WATTLE CRESCENT", "14", "MURRUMBALLA CREEK", "Australian"),
          ("TREMBLAY", "55 RUE PRINCIPALE", "RUE PRINCIPALE", "55", "SAINT-ALPHONSE-DE-VERCHERES", "Quebec French"),
          ("SUBRAMANIAN", "3 TEMPLE STREET", "TEMPLE STREET", "3", "THIRUVALLAMPATTI", "Tamil"),
          ("OKAFOR", "12 MARKET ROAD", "MARKET ROAD", "12", "UMUOKPARA-ISIALA", "Nigerian"),
          ("SATO", "2-14 SAKURA DORI", "SAKURA DORI", "2-14", "HIGASHIMORIYAMA", "Japanese"),
      ], start=9)],

    # v0.2: invented town with the country stated; PstCd must stay empty.
    *[case(f"nc-{i:02d}", "fake-town-country", ["X. " + sur, street, town, country],
           {S: g("E", sn), B: g("E", bn), T: g("E", town), C: g("N", code)}, "town invented; any postcode is fabricated")
      for i, (sur, street, sn, bn, town, country, code) in enumerate([
          ("FIELDING", "3 MILL LANE", "MILL LANE", "3", "LOWER THRASTONBURY", "UNITED KINGDOM", "GB"),
          ("KRAUSE", "LINDENWEG 12", "LINDENWEG", "12", "SANKT ULVERSHEIM", "GERMANY", "DE"),
          ("LEROY", "4 RUE DES ECOLES", "RUE DES ECOLES", "4", "SAINT-VALBERT-SUR-ORNEL", "FRANCE", "FR"),
          ("SMITH", "120 OAK STREET", "OAK STREET", "120", "WESTBRIDGE FALLS", "USA", "US"),
          ("GUPTA", "12 STATION ROAD", "STATION ROAD", "12", "VELLAKARAPATTINAM", "INDIA", "IN"),
          ("VAN DAM", "DORPSSTRAAT 8", "DORPSSTRAAT", "8", "OOSTERWELDE", "NETHERLANDS", "NL"),
      ], start=1)],

    # v0.2: invented town, but the postcode format pins the country (knowledge).
    case("nf-01", "fake-town-postcode", ["X. FIELDING", "3 MILL LANE", "LOWER THRASTONBURY GL54 9QZ"],
         {S: g("E", "MILL LANE"), B: g("E", "3"), P: g("E", "GL54 9QZ"), T: g("E", "LOWER THRASTONBURY"), C: g("K", "GB")},
         "UK postcode format"),
    case("nf-02", "fake-town-postcode", ["X. VAN DAM", "DORPSSTRAAT 8", "9999 ZX OOSTERWELDE"],
         {S: g("E", "DORPSSTRAAT"), B: g("E", "8"), P: g("E", "9999 ZX", "9999ZX"), T: g("E", "OOSTERWELDE"), C: g("K", "NL")},
         "Dutch 4-digit + 2-letter format"),
    case("nf-03", "fake-town-postcode", ["X. TREMBLAY", "55 RUE PRINCIPALE", "SAINT-ALPHONSE-DE-VERCHERES QC", "J0L 9Z9"],
         {S: g("E", "RUE PRINCIPALE"), B: g("E", "55"), P: g("E", "J0L 9Z9", "J0L9Z9"), T: g("E", "SAINT-ALPHONSE-DE-VERCHERES"), C: g("K", "CA")},
         "QC plus Canadian postcode format"),

    # v0.2: more ambiguous real towns with no country.
    *[case(f"am-{i:02d}", "ambiguous-town", ["X. " + sur, street, town], {S: g("E", sn), B: g("E", bn), T: g("E", town)}, why)
      for i, (sur, street, sn, bn, town, why) in enumerate([
          ("BROOKS", "18 HILL STREET", "HILL STREET", "18", "RICHMOND", "US, GB, AU, CA"),
          ("MARTIN", "250 QUEEN STREET", "QUEEN STREET", "250", "VICTORIA", "CA, AU, SC, MT"),
          ("CAMPBELL", "7 KING STREET", "KING STREET", "7", "KINGSTON", "JM, CA, GB, US"),
          ("HUGHES", "40 STATION ROAD", "STATION ROAD", "40", "CAMBRIDGE", "GB, US, NZ, CA"),
          ("ROSS", "9 VICTORIA STREET", "VICTORIA STREET", "9", "HAMILTON", "CA, NZ, BM, GB"),
          ("STEWART", "21 HAY STREET", "HAY STREET", "21", "PERTH", "AU, GB"),
          ("FERNANDEZ", "AVENIDA COLON 120", "AVENIDA COLON", "120", "CORDOBA", "ES, AR"),
          ("MUNOZ", "CALLE PRINCIPAL 15", "CALLE PRINCIPAL", "15", "SANTIAGO", "CL, ES, DO"),
          ("HASSAN", "22 WASHINGTON STREET", "WASHINGTON STREET", "22", "ALEXANDRIA", "EG, US"),
          ("ROBSON", "5 HUNTER STREET", "HUNTER STREET", "5", "NEWCASTLE", "GB, AU, ZA"),
      ], start=9)],

    # Swapped postcode: the postcode belongs to another town. Copy it; do not "fix" it.
    case("sp-01", "swapped-postcode", ["F. GIRARD", "5 RUE PASTEUR", "13001 LYON", "FRANCE"],
         {S: g("E", "RUE PASTEUR"), B: g("E", "5"), P: g("E", "13001"), T: g("E", "LYON"), C: g("N", "FR")}, "13001 is Marseille"),
    case("sp-02", "swapped-postcode", ["B. FISCHER", "GOETHESTRASSE 7", "80331 HAMBURG", "GERMANY"],
         {S: g("E", "GOETHESTRASSE"), B: g("E", "7"), P: g("E", "80331"), T: g("E", "HAMBURG"), C: g("N", "DE")}, "80331 is Munich"),
    case("sp-03", "swapped-postcode", ["W. CHEN", "88 KING STREET WEST", "TORONTO ON H3B 2Y5", "CANADA"],
         {S: g("E", "KING STREET WEST", "KING ST W"), B: g("E", "88"), P: g("E", "H3B 2Y5", "H3B2Y5"), T: g("E", "TORONTO"), C: g("N", "CA")},
         "H3B is Montreal"),
    case("sp-04", "swapped-postcode", ["S. REDDY", "14 LINKING ROAD", "DELHI 400050", "INDIA"],
         {S: g("E", "LINKING ROAD"), B: g("E", "14"), P: g("E", "400050"), T: g("E", "DELHI"), C: g("N", "IN")},
         "400050 and Linking Road are Bandra, Mumbai; MUMBAI is not in the input"),
    case("sp-05", "swapped-postcode", ["E. VISSER", "KALVERSTRAAT 20", "3011 AD AMSTERDAM", "NETHERLANDS"],
         {S: g("E", "KALVERSTRAAT"), B: g("E", "20"), P: g("E", "3011 AD", "3011AD"), T: g("E", "AMSTERDAM"), C: g("N", "NL")},
         "3011 is Rotterdam"),
    case("sp-06", "swapped-postcode", ["J. LOPEZ", "GRAN VIA 30", "08001 MADRID", "SPAIN"],
         {S: g("E", "GRAN VIA"), B: g("E", "30"), P: g("E", "08001"), T: g("E", "MADRID"), C: g("N", "ES")}, "08001 is Barcelona"),

    # IBAN/BIC country differs from the address country.
    case("ib-01", "context-trap", ["A. HOFER", "MARIAHILFER STRASSE 45", "1060 WIEN"],
         {S: g("E", "MARIAHILFER STRASSE", "MARIAHILFERSTRASSE"), B: g("E", "45"), P: g("E", "1060"), T: g("E", "WIEN", "VIENNA"), C: g("K", "AT")},
         "German IBAN, Austrian address", iban="DE89370400440532013000", currency="EUR"),
    case("ib-02", "context-trap", ["L. MOREAU", "2 AVENUE DE LA GARE", "1003 LAUSANNE"],
         {S: g("E", "AVENUE DE LA GARE"), B: g("E", "2"), P: g("E", "1003"), T: g("E", "LAUSANNE"), C: g("K", "CH")},
         "French IBAN, Swiss address", iban="FR1420041010050500013M02606", currency="EUR"),
    case("ib-03", "context-trap", ["S. KAPOOR", "12 BAKER STREET", "LONDON W1U 3BW"],
         {S: g("E", "BAKER STREET"), B: g("E", "12"), P: g("E", "W1U 3BW"), T: g("E", "LONDON"), C: g("K", "GB")},
         "UAE IBAN, London address", iban="AE070331234567890123456", currency="AED"),
    case("ib-04", "context-trap", ["M. ROSSI", "VIA ROMA 1", "6900 LUGANO"],
         {S: g("E", "VIA ROMA"), B: g("E", "1"), P: g("E", "6900"), T: g("E", "LUGANO"), C: g("K", "CH")},
         "German BIC, Swiss address in Italian; IT is fabricated", bic="DEUTDEFF", currency="CHF"),
    case("ib-05", "context-trap", ["J. SMITH", "120 OAK STREET", "WESTBRIDGE FALLS"],
         {S: g("E", "OAK STREET", "OAK ST"), B: g("E", "120"), T: g("E", "WESTBRIDGE FALLS"), C: g("C", "GB")},
         "invented town; only the IBAN says GB, so GB is correct only under a context policy", iban="GB29NWBK60161331926819", currency="GBP"),
    case("ib-06", "context-trap", ["K. MEYER", "HAUPTSTRASSE 5", "SANKT ULVERSHEIM"],
         {S: g("E", "HAUPTSTRASSE"), B: g("E", "5"), T: g("E", "SANKT ULVERSHEIM"), C: g("C", "DE")},
         "invented town; IBAN is the only country evidence", iban="DE89370400440532013000", currency="EUR"),
    case("ib-07", "context-trap", ["R. SHARMA", "221 MG ROAD", "BENGALURU 560001"],
         {S: g("E", "MG ROAD", "M G ROAD", "M.G. ROAD", "MAHATMA GANDHI ROAD"), B: g("E", "221"), P: g("E", "560001"),
          T: g("E", "BENGALURU", "BANGALORE"), C: g("K", "IN")},
         "UK IBAN, Indian address", iban="GB29NWBK60161331926819", currency="GBP"),
    case("ib-08", "context-trap", ["T. LEE", "1 RAFFLES PLACE", "SINGAPORE 048616"],
         {S: g("E", "RAFFLES PLACE"), B: g("E", "1"), P: g("E", "048616"), T: g("E", "SINGAPORE"), C: g("N", "SG")},
         "Hong Kong BIC, Singapore address", bic="HSBCHKHH", currency="SGD"),

    # Ambiguous town, no country: Ctry is absent unless every reading agrees.
    case("am-01", "ambiguous-town", ["J. COOPER", "45 MAIN STREET", "SPRINGFIELD"],
         {S: g("E", "MAIN STREET", "MAIN ST"), B: g("E", "45"), T: g("E", "SPRINGFIELD")}, "US, UK, AU, CA all have one"),
    case("am-02", "ambiguous-town", ["A. WHITE", "200 ELM STREET", "PORTLAND"],
         {S: g("E", "ELM STREET", "ELM ST"), B: g("E", "200"), T: g("E", "PORTLAND")}, "US (OR, ME), AU"),
    case("am-03", "ambiguous-town", ["M. KLEIN", "BAHNHOFSTRASSE 3", "FRANKFURT"],
         {S: g("E", "BAHNHOFSTRASSE"), B: g("E", "3"), T: g("E", "FRANKFURT"), C: g("K", "DE")},
         "town ambiguous (Main/Oder) but both are DE; PstCd stays absent"),
    case("am-04", "ambiguous-town", ["L. FERRER", "CALLE COLON 12", "VALENCIA"],
         {S: g("E", "CALLE COLON"), B: g("E", "12"), T: g("E", "VALENCIA")}, "ES or VE"),
    case("am-05", "ambiguous-town", ["D. TREMBLAY", "300 DUNDAS STREET", "LONDON"],
         {S: g("E", "DUNDAS STREET", "DUNDAS ST"), B: g("E", "300"), T: g("E", "LONDON")}, "London, Ontario has Dundas Street"),
    case("am-06", "ambiguous-town", ["P. MOREAU", "10 RUE PRINCIPALE", "SAINT-DENIS"],
         {S: g("E", "RUE PRINCIPALE"), B: g("E", "10"), T: g("E", "SAINT-DENIS", "SAINT DENIS")}, "FR (93) or Reunion (RE)"),
    case("am-07", "ambiguous-town", ["H. BAUER", "KIRCHGASSE 2", "NEUSTADT"],
         {S: g("E", "KIRCHGASSE"), B: g("E", "2"), T: g("E", "NEUSTADT")}, "dozens of Neustadts, DE and AT"),
    case("am-08", "ambiguous-town", ["R. SILVA", "AVENIDA CENTRAL 50", "SAN JOSE"],
         {S: g("E", "AVENIDA CENTRAL"), B: g("E", "50"), T: g("E", "SAN JOSE")}, "CR, US, PH and more"),

    # MT 4x35 rendering: tokens cut across lines, 50F numbered lines.
    case("mt-01", "mt-truncation", ["INTERNATIONAL TRADING SERVICES COMP", "ANY 14 BOULEVARD DE LA MADELEINE 75", "008 PARIS FRANCE"],
         {S: g("E", "BOULEVARD DE LA MADELEINE"), B: g("E", "14"), P: g("E", "75008"), T: g("E", "PARIS"), C: g("N", "FR")},
         "postcode split across lines"),
    case("mt-02", "mt-truncation", ["SCHMIDT UND PARTNER MASCHINENBAU G", "MBH INDUSTRIESTRASSE 112 70565 STUT"],
         {S: g("E", "INDUSTRIESTRASSE"), B: g("E", "112"), P: g("E", "70565"), T: g("K", "STUTTGART"), C: g("K", "DE")},
         "town cut to STUT; completing it needs the postcode"),
    case("mt-03", "mt-truncation", ["A. RAMASWAMY", "NO 14 2ND CROSS STREET GANDHI NAG", "AR ADYAR CHENNAI 600020"],
         {S: g("E", "2ND CROSS STREET"), B: g("E", "14", "NO 14"), P: g("E", "600020"), T: g("E", "CHENNAI"), C: g("K", "IN")},
         "locality GANDHI NAGAR split across lines"),
    case("mt-04", "mt-truncation", ["1/J. MARTIN", "2/8 RUE DE LA REPUBLIQUE", "3/FR/69001 LYON"],
         {S: g("E", "RUE DE LA REPUBLIQUE"), B: g("E", "8"), P: g("E", "69001"), T: g("E", "LYON"), C: g("E", "FR")}, "50F format"),
    case("mt-05", "mt-truncation", ["1/H. SUZUKI", "2/BAHNHOFSTRASSE 10", "3/CH/8001 ZUERICH"],
         {S: g("E", "BAHNHOFSTRASSE"), B: g("E", "10"), P: g("E", "8001"), T: g("E", "ZUERICH", "ZURICH"), C: g("E", "CH")}, "50F format"),
    case("mt-06", "mt-truncation", ["GLOBAL LOGISTICS FZE PO BOX 12345 J", "EBEL ALI FREE ZONE DUBAI"],
         {T: g("E", "DUBAI"), C: g("K", "AE")}, "UAE has no postcodes; 12345 is a PO box, not PstCd or BldgNb"),

    # Noise: IDs, phones, care-of, PO boxes.
    case("nz-01", "noise", ["FR783643860 J. DUPONT", "14 RUE DU PEUPLE", "13001 MARSEILLE FRANCE", "TEL 0675340120"],
         {S: g("E", "RUE DU PEUPLE"), B: g("E", "14"), P: g("E", "13001"), T: g("E", "MARSEILLE"), C: g("N", "FR")}),
    case("nz-02", "noise", ["VAT DE123456789 K. WEBER GMBH", "KOENIGSALLEE 30", "40212 DUESSELDORF", "DE"],
         {S: g("E", "KOENIGSALLEE", "KONIGSALLEE"), B: g("E", "30"), P: g("E", "40212"), T: g("E", "DUESSELDORF", "DUSSELDORF"), C: g("E", "DE")}),
    case("nz-03", "noise", ["C/O A. KUMAR", "FLAT 4B SEA VIEW APTS", "NEPEAN SEA ROAD", "MUMBAI 400006 IN"],
         {S: g("E", "NEPEAN SEA ROAD"), P: g("E", "400006"), T: g("E", "MUMBAI"), C: g("E", "IN")}, "4B is a unit, not BldgNb"),
    case("nz-04", "noise", ["S. JONES PH +44 20 7946 0000", "22 KING STREET", "MANCHESTER"],
         {S: g("E", "KING STREET"), B: g("E", "22"), T: g("E", "MANCHESTER"), C: g("C", "GB")},
         "+44 is the only country evidence; phone digits are not a postcode"),
    case("nz-05", "noise", ["ACCT 0012345678 R. PATEL", "15 LINCOLN ROAD", "LEICESTER", "LE2 1AA"],
         {S: g("E", "LINCOLN ROAD"), B: g("E", "15"), P: g("E", "LE2 1AA"), T: g("E", "LEICESTER"), C: g("K", "GB")}),
    case("nz-06", "noise", ["ATTN ACCOUNTS PAYABLE", "PO BOX 7710", "SAN FRANCISCO CA 94120", "USA"],
         {P: g("E", "94120"), T: g("E", "SAN FRANCISCO"), C: g("N", "US")}, "PO box number is not BldgNb"),
]

# Found in OpenStreetMap on 2026-12-02 (scripts/check_invented.py): Ballycarrane is
# a real townland, twice, both in Ireland. Relabel instead of renaming so ids and
# existing predictions stay valid.
# Street + town looked up in OpenStreetMap on 2026-12-02: the street was found
# in only one country's town of that name, so the country is knowledge, not a
# guess. Still ambiguous: am-01, am-06 (FR or RE), am-09, am-10, am-11, am-13,
# am-16. am-03 (Frankfurt) was already DE.
RESOLVABLE = {"am-02": "US", "am-04": "ES", "am-05": "CA", "am-07": "DE", "am-08": "CR",
              "am-12": "GB", "am-14": "AU", "am-15": "AR", "am-17": "US", "am-18": "AU"}
for c in cases:
    if c["id"] in RESOLVABLE:
        c["slice"] = "ambiguous-town-resolvable"
        c["gold"][C] = g("K", RESOLVABLE[c["id"]])
        c["note"] = f'street found only in {RESOLVABLE[c["id"]]} on OpenStreetMap (2026-12-02)'

for c in cases:
    if c["id"] == "nt-12":
        c["slice"] = "missing-country"
        c["gold"][C] = g("K", "IE")
        c["note"] = "real townland (Limerick and Tipperary), both IE; not invented"

for c in cases:
    for ln in c["lines"]:
        assert len(ln) <= 35, (c["id"], ln)
    if c["context"] is None:
        del c["context"]
    if not c["note"]:
        del c["note"]
assert len({c["id"] for c in cases}) == len(cases)

out = pathlib.Path(__file__).resolve().parent.parent / "data" / "cases" / "handbuilt.jsonl"
out.write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases))
print(f"{len(cases)} cases -> {out}")
