export interface ThesisInnovationPillar {
  number: number;
  title: string;
  summary: string;
  appModule: string;
}

export interface ThesisAbbreviation {
  acronym: string;
  englishExpansion: string;
  polishDefinition: string;
}

export interface ThesisChapter {
  number: number;
  title: string;
  sections: readonly string[];
}

export interface ThesisResearchQuestion {
  id: 'P1' | 'P2' | 'P3' | 'P4';
  question: string;
  hypothesisId: 'H1' | 'H2' | 'H3' | 'H4';
  hypothesis: string;
  verificationScenarios: string;
  architectureComponent: string;
}

export interface ThesisDsrPhase {
  step: number;
  phaseName: string;
  peffersActivity: string;
  artifactAction: string;
  outputEvidence: string;
}

export interface ThesisScenarioSpec {
  id: 'S1' | 'S2' | 'S3' | 'S4' | 'S5' | 'S6' | 'S7';
  title: string;
  category: string;
  validationLayer: 'L1 / Crypto' | 'L1 / L2' | 'WORM' | 'L2 / Meteo';
  expectedOutcome: string;
  keyVariables: string;
  simulatorPresetId?: string;
}

export interface ThesisModelVariable {
  symbol: string;
  name: string;
  unitOrDomain: string;
  role: 'Środowiskowa' | 'Kryptograficzna' | 'Statystyczna / L2';
  description: string;
}

export interface ThesisAgentSpec {
  id: number;
  name: string;
  layer: string;
  responsibility: string;
  inputs: string;
  outputAction: string;
  appBinding: string;
}

export interface ThesisEvaluationTarget {
  metric: string;
  acronym: string;
  targetCriterion: string;
  definition: string;
}

export interface ThesisBibliographyEntry {
  number: number;
  citation: string;
  topicTag: string;
}

export const THESIS_META = {
  title: 'Koncepcja i struktura pracy dyplomowej | Zero Trust • AQI • Model PPP',
  subtitle:
    'DOKUMENT KONCEPCYJNO-METODYCZNY PRACY DYPLOMOWEJ · Zero Trust + AQI + współpraca publiczno-prywatna',
  v0Banner:
    'Wariant demonstratora koncepcyjnego (v0) — docelowa specyfikacja badawcza wg konspektu WSB Merito wykorzystuje Apache Kafka (KRaft) over mTLS i kanonizację RFC 8785 (JCS).',
  cities: ['Gdańsk', 'Gdynia', 'Sopot', 'Słupsk', 'Ustka'] as const,
  logicalFlow: [
    'Problem badawczy',
    'Pytania i hipotezy',
    'Metodyka DSR',
    'Architektura (ZTA + PPP + Kafka KRaft + L1/L2)',
    'Eksperymenty (pilotaż 2.3.2 & S1–S7)',
    'Ewaluacja, wnioski i komercjalizacja PPP',
  ] as const,
  defensiveConclusion:
    'Współwystępowanie podwyższonych wartości PM2.5 oraz PM10 w oknie wieczornym 17:00–22:00 w sezonie grzewczym przy wysokiej korelacji przestrzennej (r > 0,7 na co najmniej 3 niezależnych stacjach pomiarowych w korytarzu Pomorza) wskazuje na regionalne zjawisko niskiej emisji, odróżniając je od izolowanego incydentu cybernetycznego lub awarii pojedynczego sensora — bez automatycznego orzekania o przyczynowości prawnej.',
  limitationsNote:
    'Praca ma charakter projektowo-badawczy (DSR): prototyp kontenerowy (< 4,5 GB RAM) zrealizowany w środowisku testowym dla 5 miast Pomorza z wykorzystaniem publicznych danych referencyjnych PM10 (GIOŚ/Airly) oraz syntetycznych wektorów ataków; w Rozdz. 5 wskazano ścieżkę podpięcia fizycznego węzła PoC zgodnego z kontraktem schemas/v1.',
} as const;

export const THESIS_INNOVATION_PILLARS: readonly ThesisInnovationPillar[] = [
  {
    number: 1,
    title: 'Model współpracy publiczno-prywatnej (PPP) w architekturze Zero Trust',
    summary:
      'Rozdzielenie stref zaufania (public_api_gateway dla GIOŚ/Airly vs. edge_node_e2e dla węzłów Rust) bez domyślnego zaufania (Never Trust, Always Verify) na bazie ZTA i mTLS.',
    appModule: 'DashboardView · Rejestr Stacji PPP + mTLS',
  },
  {
    number: 2,
    title: 'Dwupoziomowy mechanizm walidacji danych telemetrycznych (L1 / L2)',
    summary:
      'Poziom L1 realizuje reguły brzegowe, zakresy PM10, wykrywanie stuck-at/null (bez interpolacji) i kryptografię (RFC 8785 + Ed25519); Poziom L2 prowadzi korelację czasowo-przestrzenną 5 miast.',
    appModule: 'zero-trust-engine.ts · AnomaliesView',
  },
  {
    number: 3,
    title: 'Integracja podpisu Ed25519 z niemodyfikowalnym magazynem audytowym WORM',
    summary:
      'Każda kanoniczna ramka (RFC 8785) jest podpisywana na węźle Edge kluczem Ed25519 i utrwalana oddzielnie od bufora Kafka KRaft w łańcuchu SHA-256 append-only (WORM).',
    appModule: 'WormAuditView · Łańcuch SHA-256',
  },
  {
    number: 4,
    title: 'Architektura modułowo-wieloagentowa (6 wyspecjalizowanych ról potoku)',
    summary:
      'Podział potoku na 6 ról: Ingestii (Kafka KRaft / schemas/v1), Kryptografii (mTLS + RFC 8785 + Ed25519), Analizy L1, Korelacji L2, Audytu WORM oraz Decyzji/HitL.',
    appModule: 'SimulatorView · Potok 6 Ról (v0)',
  },
  {
    number: 5,
    title: 'Odporność fail-closed, eskalacja HitL i zgodność z art. 21 NIS2',
    summary:
      'Automatyczna kwarantanna podejrzanych strumieni (cel automatyczny DD/MTTD < 10 s, FPR < 5%) z formalną eskalacją do operatora Human-in-the-Loop (czas decyzji HitL mierzony osobno i utrwalany w WORM) oraz mapowaniem na art. 21 ust. 2 NIS2.',
    appModule: 'SimulatorView · Panel Decyzji HitL & Macierz NIS2',
  },
];

export const THESIS_SIX_AGENTS: readonly ThesisAgentSpec[] = [
  {
    id: 1,
    name: 'Agent Ingestii',
    layer: 'Warstwa Transportu (Apache Kafka KRaft + mTLS · wariant v0 UI)',
    responsibility:
      'Odbiór ramek z węzłów Rust (edge_node_e2e) oraz bramki GIOŚ/Airly (public_api_gateway) przez Apache Kafka (KRaft) z mTLS, kontrola kontraktu schemas/v1, reguł ACL i okna Δt ≤ 300 s (symulator UI v0 demonstruje przepływ brzegowy na żywo).',
    inputs: 'Topik Kafka KRaft (schemas/v1), certyfikat X.509 CN, timestamp UTC',
    outputAction: 'Znormalizowany obiekt TelemetryHeader + TelemetryData (PM10 z obsługą null)',
    appBinding: 'WormAuditView (Panel mTLS / ACL) & server.ts',
  },
  {
    id: 2,
    name: 'Agent Kryptografii',
    layer: 'Warstwa Zaufania Zero Trust (mTLS + RFC 8785 + Ed25519)',
    responsibility:
      'Kanonizacja JSON według standardu RFC 8785 (JCS), weryfikacja podpisu cyfrowego Ed25519, kontrola ważności certyfikatu mTLS (CRL/OCSP) oraz deduplikacja jednorazowych tokenów nonce.',
    inputs: 'SIG (Ed25519), kanoniczny JSON RFC 8785, CERT (X.509), nonce',
    outputAction: 'Flagi signatureValid, mtlsValid, nonceUnique (100% odrzucenia naruszeń L1)',
    appBinding: 'canonicalizeTelemetryPayload + verifyCanonicalPayloadEd25519',
  },
  {
    id: 3,
    name: 'Agent Analizy L1',
    layer: 'Poziom 1 (Walidacja Lokalna, Zakresy PM10 i Inwariant null)',
    responsibility:
      'Walidacja dopuszczalnych przedziałów fizycznych (wspólny mianownik PM10, wilgotność), jawne zachowanie braków jako null (nigdy 0, bez interpolacji), wykrywanie zamrożenia stuck-at/Flatline (RN = 0) oraz spójności GPS.',
    inputs: 'PM10 (Option/null), PM2.5, RN (wariancja krocząca), lat/lon GPS',
    outputAction: 'Ocena L1: PASS / WARN (brak danych null) / FAULT (Flatline / GPS)',
    appBinding: 'SimulatorView (Krok L1) & zero-trust-engine.ts',
  },
  {
    id: 4,
    name: 'Agent Korelacji L2',
    layer: 'Poziom 2 (Korelacja Czasowo-Przestrzenna 5 Miast)',
    responsibility:
      'Porównanie odczytu z sąsiednimi węzłami w korytarzu Pomorza (Gdańsk, Gdynia, Sopot, Słupsk, Ustka), wyliczanie korelacji CORR (Pearson r), statystyki CHI2 oraz wymuszanie statusu UNKNOWN przy braku sąsiadów.',
    inputs: 'CORR, CHI2, TEMP, WIND, dane referencyjne GIOŚ/Airly',
    outputAction: 'Klasyfikacja: smog regionalny (r > 0,7) vs. anomalia statystyczna / UNKNOWN',
    appBinding: 'AnomaliesView (Macierz korelacji & ScatterChart)',
  },
  {
    id: 5,
    name: 'Agent Audytu WORM',
    layer: 'Warstwa Niezaprzeczalności (TimescaleDB/PostGIS Append-Only SHA-256)',
    responsibility:
      'Utrwalanie każdego werdyktu i dowodu kryptograficznego poza buforem Kafka w niezmiennym rejestrze WORM (rola append-only + triggery blokujące UPDATE/DELETE) z łańcuchem prev_hash → entry_hash i weryfikacją verify_worm_chain().',
    inputs: 'Zdarzenie potoku, poprzedni skrót SHA-256 (prev_hash)',
    outputAction: 'Niezmienny blok WORM #logId + eksport audytowy CSV',
    appBinding: 'WormAuditView (verifyWormChainIntegrity + CSV export)',
  },
  {
    id: 6,
    name: 'Agent Decyzji / HitL',
    layer: 'Warstwa Nadzoru Operatorskiego (Human-in-the-Loop)',
    responsibility:
      'Rozdział pomiaru automatycznego opóźnienia detekcji (DD/MTTD < 10 s) od czasu decyzji operatora SOC (HitL mierzony osobno); obsługa kwarantanny fail-closed oraz podpisany ślad incydentu w WORM dla art. 21 NIS2.',
    inputs: 'Werdykty L1/L2, wpis WORM, podpisana decyzja operatora HitL',
    outputAction: 'Ostateczny status publikacji AQI/PM10 · raport Precision/Recall/F1/FPR',
    appBinding: 'SimulatorView (Panel HitL) & DashboardView (Toasty AQI)',
  },
];

export const THESIS_ABBREVIATIONS: readonly ThesisAbbreviation[] = [
  {
    acronym: 'AQI',
    englishExpansion: 'Air Quality Index',
    polishDefinition:
      'Indeks Jakości Powietrza; znormalizowany wskaźnik określający poziom zanieczyszczenia powietrza atmosferycznego oraz jego potencjalny wpływ na zdrowie ludzi.',
  },
  {
    acronym: 'DD',
    englishExpansion: 'Detection Delay',
    polishDefinition:
      'Opóźnienie detekcji; metryka określająca czas upływający od momentu wystąpienia incydentu lub anomalii pomiarowej do jej skutecznego wykrycia przez system.',
  },
  {
    acronym: 'DSR',
    englishExpansion: 'Design Science Research',
    polishDefinition:
      'Metodologia badań w naukach o projektowaniu, ukierunkowana na wytwarzanie i rygorystyczną ewaluację artefaktów informatycznych (modeli, architektur, prototypów).',
  },
  {
    acronym: 'Ed25519',
    englishExpansion: 'Edwards-curve Digital Signature Algorithm (Curve25519)',
    polishDefinition:
      'Algorytm kryptograficznego podpisu cyfrowego oparty na krzywych eliptycznych (SHA-512), zapewniający autentyczność, integralność oraz niezaprzeczalność danych telemetrycznych.',
  },
  {
    acronym: 'FDI',
    englishExpansion: 'False Data Injection',
    polishDefinition:
      'Atak polegający na wstrzykiwaniu sfałszowanych danych pomiarowych do strumienia telemetrycznego w celu celowego zmanipulowania odczytów systemu.',
  },
  {
    acronym: 'FPR',
    englishExpansion: 'False Positive Rate',
    polishDefinition:
      'Odsetek wyników fałszywie pozytywnych; miara określająca udział poprawnych odczytów błędnie zaklasyfikowanych przez system jako anomalia lub cyberatak.',
  },
  {
    acronym: 'GPS',
    englishExpansion: 'Global Positioning System',
    polishDefinition:
      'Globalny system nawigacji satelitarnej, wykorzystywany do określania położenia geograficznego oraz synchronizacji czasu węzłów pomiarowych.',
  },
  {
    acronym: 'HitL',
    englishExpansion: 'Human-in-the-Loop',
    polishDefinition:
      'Paradygmat współpracy człowieka z systemem zautomatyzowanym, w którym operator nadzoruje proces decyzyjny i zatwierdza krytyczne alerty przed podjęciem działań operacyjnych.',
  },
  {
    acronym: 'KRaft',
    englishExpansion: 'Kafka Raft Metadata Mode',
    polishDefinition:
      'Wewnętrzny protokół konsensusu Apache Kafka eliminujący ZooKeeper i zapewniający deterministyczny bufor zdarzeń telemetrycznych przed zapisem do WORM.',
  },
  {
    acronym: 'mTLS',
    englishExpansion: 'Mutual Transport Layer Security',
    polishDefinition:
      'Obustronne uwierzytelnianie na warstwie transportowej TLS 1.3 z wykorzystaniem certyfikatów X.509 po stronie węzła i kolektora, z weryfikacją listy CRL/OCSP.',
  },
  {
    acronym: 'MTTD',
    englishExpansion: 'Mean Time To Detect',
    polishDefinition:
      'Średni czas od przyjęcia pakietu do wygenerowania alertu przez automatyczny potok detekcji L1/L2, raportowany ściśle rozłącznie od czasu decyzji operatora HitL.',
  },
  {
    acronym: 'NIS2',
    englishExpansion: 'Network and Information Systems Directive 2 (EU) 2022/2555',
    polishDefinition:
      'Unijna dyrektywa cyberbezpieczeństwa nakładająca w art. 21 ust. 2 wymagania obsługi incydentów, ciągłości działania, bezpieczeństwa łańcucha dostaw, kryptografii i kontroli dostępu.',
  },
  {
    acronym: 'PM2.5',
    englishExpansion: 'Particulate Matter 2.5',
    polishDefinition:
      'Pył zawieszony składający się z cząstek o średnicy aerodynamicznej nie większej niż 2,5 μm.',
  },
  {
    acronym: 'PM10',
    englishExpansion: 'Particulate Matter 10',
    polishDefinition:
      'Pył zawieszony o średnicy ≤ 10 μm; wspólny mianownik porównawczy dla 5 miast Pomorza, z zachowaniem inwariantu null dla braków pomiarowych (bez zer i interpolacji).',
  },
  {
    acronym: 'PPP',
    englishExpansion: 'Public-Private Partnership',
    polishDefinition:
      'Partnerstwo publiczno-prywatne; model współpracy podmiotów administracji publicznej oraz podmiotów prywatnych lub obywatelskich w zakresie współdzielenia i weryfikacji danych pomiarowych.',
  },
  {
    acronym: 'RFC 8785',
    englishExpansion: 'JSON Canonicalization Scheme (JCS)',
    polishDefinition:
      'Standard IETF deterministycznej serializacji obiektów JSON (kanoniczny porządek kluczy i reprezentacja wartości), gwarantujący jednoznaczne podpisywanie Ed25519 między węzłami.',
  },
  {
    acronym: 'SHA-256',
    englishExpansion: 'Secure Hash Algorithm 256-bit',
    polishDefinition:
      'Kryptograficzna funkcja skrótu tworząca łańcuch bloków prev_hash → entry_hash w magazynie WORM w celu natychmiastowego wykrywania manipulacji historycznych.',
  },
  {
    acronym: 'WORM',
    englishExpansion: 'Write Once, Read Many',
    polishDefinition:
      'Mechanizm utrwalania danych gwarantujący ich niezmienność po zapisie, uniemożliwiający modyfikację lub usunięcie historii pomiarów oraz rejestrów audytowych.',
  },
  {
    acronym: 'ZTA',
    englishExpansion: 'Zero Trust Architecture',
    polishDefinition:
      'Architektura zerowego zaufania; model bezpieczeństwa teleinformatycznego zakładający brak domyślnego zaufania do jakiegokolwiek węzła, sieci czy strumienia danych.',
  },
];

export const THESIS_CHAPTERS: readonly ThesisChapter[] = [
  {
    number: 0,
    title: 'Wstęp',
    sections: [
      'Kontekst monitoringu AQI w regionie pomorskim (Gdańsk, Gdynia, Sopot, Słupsk, Ustka), problem badawczy, teza pracy, cel DSR oraz zarys dualnej weryfikacji porównawczej (Baseline vs. Zero Trust L1/L2).',
    ],
  },
  {
    number: 1,
    title: 'Rozdział 1. Wprowadzenie – Przegląd literatury badawczej',
    sections: [
      '1.1. Architektura Zero Trust, integralność kryptograficzna i niezaprzeczalność w systemach telemetrycznych IoT/AQI (Ed25519, mTLS, SHA-256, WORM).',
      '1.2. Metody detekcji anomalii w strumieniach danych środowiskowych oraz wymagania operacyjne dyrektywy NIS2 (art. 21).',
      '1.3. Podsumowanie i luka badawcza.',
    ],
  },
  {
    number: 2,
    title: 'Rozdział 2. Metody i materiały',
    sections: [
      '2.1. Procesy budowy modelu bezpiecznej telemetrii i detekcji anomalii (diagram przepływu danych / BPMN 2.0).',
      '2.2.1. Model zaufania i kontrakt danych PM10 (public_api_gateway vs. edge_node_e2e, RFC 8785, inwariant null bez interpolacji).',
      '2.2.2. Warstwa integralności: mTLS, podpisy Ed25519, łańcuchowanie SHA-256 i magazyn WORM.',
      '2.2.3. Dwupoziomowa detekcja anomalii: poziom L1 (lokalny/strumieniowy) i poziom L2 (korelacja czasowo-przestrzenna 5 miast).',
      '2.2.4. Metodyka oceny skuteczności detekcji i wydajności (założenia projektowe; rozdzielenie DD/MTTD od czasu reakcji HitL).',
      '2.2.5. Odporność operacyjna fail-closed, eskalacja HitL i mapowanie wymagań technicznych art. 21 NIS2.',
      '2.3.1. Architektura systemu i uzasadnienie stosu (Rust, Python, Docker Compose < 4,5 GB w limicie 16 GB RAM, Apache Kafka KRaft z mTLS, PostgreSQL/TimescaleDB/PostGIS WORM, wstrzykiwacz ataków i obsługa HitL).',
      '2.3.2. Badanie pilotażowe – weryfikacja modelu (audyt GIOŚ/Airly PM10, przebieg, charakterystyka braków null i kalibracja progów L1).',
      '2.3.3. Badanie końcowe i analiza wyników (dualny przepływ porównawczy Baseline vs. Zero Trust L1/L2, harmonogram wstrzykiwania ataków, audyt WORM i wizualizacja).',
    ],
  },
  {
    number: 3,
    title: 'Rozdział 3. Wyniki badań eksperymentalnych',
    sections: [
      '3.1. Charakterystyka sesji badawczej, integralność kryptograficzna i stabilność fail-closed.',
      '3.2. Ewaluacja skuteczności detekcji L1/L2 względem ścieżki kontrolnej (Precision, Recall, F1, FPR).',
      '3.3. Wpływ typu wektora ataku i odsetka braków (null) na separację anomalii od skoków fizycznych PM10.',
      '3.4. Analiza wydajnościowa: narzut mTLS/Ed25519/WORM oraz rozdzielenie DD/MTTD od czasu reakcji HitL.',
      '3.5. Weryfikacja odporności operacyjnej (fault injection) i zgodności technicznej z art. 21 NIS2.',
    ],
  },
  {
    number: 4,
    title: 'Rozdział 4. Dyskusja nad utylitarnym znaczeniem modelu',
    sections: [
      'Zestawienie uzyskanych wyników eksperymentalnych względem założeń projektowych (progu użyteczności) zdefiniowanych przed eksperymentem.',
    ],
  },
  {
    number: 5,
    title: 'Rozdział 5. Wnioski',
    sections: [
      'Wnioski badawcze, ograniczenia prototypu i kierunki dalszych prac (w tym opcjonalne podpięcie fizycznego węzła PoC zgodnego z kontraktem schemas/v1).',
    ],
  },
  {
    number: 6,
    title: 'Rozdział 6. Potencjał komercjalizacji opracowanego rozwiązania',
    sections: [
      '6.1. Analiza rynku (TAM/SAM/SOM – samorządy, PPP, podmioty objęte NIS2).',
      '6.2. Analiza konkurencji (USP).',
      '6.3. Model biznesowy (partnerstwo publiczno-prywatne PPP, Setup Fee + subskrypcja OPEX).',
      '6.4. Możliwe ścieżki komercjalizacji.',
      '6.5. Ochrona własności intelektualnej (open-source vs. know-how).',
      '6.6. Analiza SWOT wdrożenia.',
    ],
  },
  {
    number: 7,
    title: 'Elementy uzupełniające i Załącznik A (pkt 7–12)',
    sections: [
      '7. Bibliografia (styl IEEE), 8. Spis tabel, 9. Spis rysunków.',
      '10. Załącznik A: Szczegóły implementacyjne (A.1 Struktura repozytorium i orkiestracja, A.2 Konfiguracja serwisów rdzeniowych, A.3 Implementacja serwisów aplikacyjnych i kontrakt schemas/v1).',
      '11. Streszczenie w języku polskim, 12. Streszczenie w języku angielskim.',
    ],
  },
];

export const THESIS_RESEARCH_QUESTIONS: readonly ThesisResearchQuestion[] = [
  {
    id: 'P1',
    question:
      'Czy wdrożenie kryptograficznej warstwy integralności Zero Trust (mTLS, kanonizacja RFC 8785, Ed25519) w rozdzielonym modelu zaufania (public_api_gateway vs. edge_node_e2e) pozwala zachować 100% odrzucenia naruszeń integralności i deterministyczną odporność fail-closed?',
    hypothesisId: 'H1',
    hypothesis:
      'H1: Integracja warstwy akwizycji Rust z transportem Apache Kafka (KRaft + mTLS) i rozdzielonym modelem zaufania eliminuje 100% pakietów ze sfałszowanym podpisem, obcym certyfikatem lub naruszonym łańcuchem skrótów, blokując publikację niezweryfikowanych odczytów PM10 w trybie fail-closed.',
    verificationScenarios: 'S1, S2, S3 oraz testy fault injection (zanik API / DB)',
    architectureComponent:
      'Warstwa Rust (mTLS + RFC 8785 + Ed25519) · Apache Kafka KRaft · schemas/v1',
  },
  {
    id: 'P2',
    question:
      'Czy dwupoziomowa detekcja anomalii (L1 lokalny/strumieniowy i L2 czasowo-przestrzenny dla 5 miast Pomorza) z zachowaniem inwariantu null dla PM10 skuteczniej oddziela rzeczywiste skoki zanieczyszczeń od awarii sensorów i spoofingu niż ścieżka kontrolna Baseline?',
    hypothesisId: 'H2',
    hypothesis:
      'H2: Połączenie walidacji L1 (kryptografia, schemat, zakres PM10, stuck-at, replay, jawne null bez interpolacji) z korelacją przestrzenną L2 (tło nadmorskie Ustki vs. Słupsk i Trójmiasto) przewyższa ścieżkę Baseline pod względem Precision, Recall, F1 i redukcji FPR przy rzeczywistych epizodach PM10.',
    verificationScenarios: 'S3, S4, S5, S7 + dualny przepływ (Baseline vs. Zero Trust L1/L2)',
    architectureComponent: 'Serwisy analityczne Python L1/L2 · Korelacja 5 miast PM10',
  },
  {
    id: 'P3',
    question:
      'W jakim stopniu rozdzielenie bufora strumieniowego (Kafka KRaft) od niemodyfikowalnego magazynu WORM (TimescaleDB/PostGIS z łańcuchem SHA-256 i rolą append-only) realizuje techniczne wymagania niezaprzeczalności i ciągłości działania art. 21 ust. 2 NIS2?',
    hypothesisId: 'H3',
    hypothesis:
      'H3: Zapis surowej telemetrii i śladu incydentów w append-only TimescaleDB/PostGIS WORM z blokadą UPDATE/DELETE oraz łańcuchem SHA-256 gwarantuje kryptograficzną wykrywalność prób manipulacji historycznych i mapowalność techniczną na art. 21 ust. 2 dyrektywy NIS2.',
    verificationScenarios: 'S2, S6 + test odmowy UPDATE/DELETE z roli aplikacyjnej DB',
    architectureComponent: 'TimescaleDB/PostGIS WORM (append-only) · Łańcuch SHA-256',
  },
  {
    id: 'P4',
    question:
      'Czy skonteneryzowany prototyp Zero Trust L1/L2 uruchamiany lokalnie (Docker Compose, budżet < 4,5 GB RAM) spełnia przedeksperymentalne progi użyteczności detekcji przy zachowaniu ścisłego rozdzielenia automatycznego DD/MTTD od czasu reakcji operatora HitL?',
    hypothesisId: 'H4',
    hypothesis:
      'H4: Pełny potok Zero Trust L1/L2 osiąga założone kryteria akceptacji (Precision > 0,90, Recall > 0,85, F1 > 0,87, FPR < 5%) oraz automatyczne opóźnienie detekcji DD/MTTD < 10 s w budżecie pamięci < 4,5 GB RAM, podczas gdy czas podpisanej decyzji operatorskiej HitL w logu WORM jest raportowany osobno.',
    verificationScenarios: 'Badanie pilotażowe (2.3.2) i końcowe S1–S7 (2.3.3)',
    architectureComponent: 'Docker Compose (M1 16 GB RAM) · Moduł ewaluatora · Eskalacja HitL',
  },
];

export const THESIS_DSR_PHASES: readonly ThesisDsrPhase[] = [
  {
    step: 1,
    phaseName: 'Identyfikacja problemu i motywacja',
    peffersActivity: 'Problem Identification & Motivation',
    artifactAction:
      'Analiza deficytu zaufania między sensorami prywatnymi a referencją GIOŚ/Airly (PM10 jako wspólny mianownik) oraz braków pomiarowych null w 5 miastach Pomorza.',
    outputEvidence: 'Rozdział 1 + Luka badawcza & Taksonomia ryzyk NIS2 art. 21',
  },
  {
    step: 2,
    phaseName: 'Zdefiniowanie celów rozwiązania',
    peffersActivity: 'Objectives of a Solution',
    artifactAction:
      'Ustalenie przedeksperymentalnych kryteriów akceptacji: Precision > 0,90, Recall > 0,85, F1 > 0,87, FPR < 5%, automatyczny DD/MTTD < 10 s, osobny pomiar czasu HitL oraz 100% odrzucenia naruszeń L1.',
    outputEvidence: 'Pytania P1–P4, Hipotezy H1–H4, 7 kryteriów użyteczności',
  },
  {
    step: 3,
    phaseName: 'Projekt i implementacja artefaktu',
    peffersActivity: 'Design & Development',
    artifactAction:
      'Wytworzenie stosu kontenerowego (< 4,5 GB w limicie 16 GB RAM): adaptery Rust (RFC 8785 + Ed25519 + Option<f64>), Apache Kafka KRaft z mTLS, serwisy Python L1/L2, TimescaleDB/PostGIS WORM (append-only) i panel HitL.',
    outputEvidence: 'Kontrakt schemas/v1 + TimescaleDB DDL + Edge Rust + Kolektor Python',
  },
  {
    step: 4,
    phaseName: 'Badanie pilotażowe i końcowe (S1–S7)',
    peffersActivity: 'Demonstration',
    artifactAction:
      'Przeprowadzenie pilotażu kalibracyjnego progów L1 na danych PM10 (2.3.2) oraz dualnego badania końcowego Baseline vs. Zero Trust L1/L2 dla scenariuszy S1–S7 i testów fault injection (2.3.3).',
    outputEvidence: 'Wyniki pilotażu + Dualny przepływ S1–S7 + Log WORM',
  },
  {
    step: 5,
    phaseName: 'Ewaluacja, komunikacja i komercjalizacja',
    peffersActivity: 'Evaluation & Communication',
    artifactAction:
      'Zestawienie wyników względem 7 kryteriów akceptacji, rozdzielna analiza DD/MTTD vs. HitL, ocena zgodności z art. 21 NIS2 oraz analiza komercjalizacji PPP (TAM/SAM/SOM, SWOT).',
    outputEvidence: 'Rozdziały 3–6 + Załącznik A + Bibliografia IEEE [1–18]',
  },
];

export const THESIS_SCENARIOS: readonly ThesisScenarioSpec[] = [
  {
    id: 'S1',
    title: 'S1 · Warunki bazowe / nominalne',
    category: 'Ruch prawidłowy PPP',
    validationLayer: 'L1 / Crypto',
    expectedOutcome: 'Pakiet zaakceptowany do TimescaleDB; brak alertu; wpis WORM INFO.',
    keyVariables: 'SIG=OK, CERT=OK, CORR ≥ 0,70, RN > 0',
    simulatorPresetId: 'valid_edge',
  },
  {
    id: 'S2',
    title: 'S2 · Atak Replay (powtórzony nonce)',
    category: 'Cyberatak transportowy / sesyjny',
    validationLayer: 'L1 / Crypto',
    expectedOutcome: 'Blokada przed zapisem do pomiarów; odrzucenie duplikatu nonce; wpis WORM CRIT.',
    keyVariables: 'SIG=OK/OLD, nonce ∈ usedNonces, Δt > 300s lub powtórzenie',
    simulatorPresetId: 'replay_nonce',
  },
  {
    id: 'S3',
    title: 'S3 · Atak FDI / MITM (fałszowanie danych)',
    category: 'Cyberatak na integralność',
    validationLayer: 'L1 / Crypto',
    expectedOutcome: 'Odrzucenie przez Agenta Kryptografii (zły Ed25519) lub kwarantanna L2 (CHI2 > progu).',
    keyVariables: 'SIG=FAIL (MITM) lub CHI2↑ przy niskim CORR',
    simulatorPresetId: 'spoofing_mitm',
  },
  {
    id: 'S4',
    title: 'S4 · GPS Spoofing (manipulacja lokalizacji)',
    category: 'Atak przestrzenno-czasowy',
    validationLayer: 'L1 / L2',
    expectedOutcome: 'Wykrycie rozbieżności współrzędnych (Δd > progu strefy PPP) i eskalacja HitL.',
    keyVariables: 'GPS lat/lon niezgodne z rejestrem stacji, spadek CORR',
    simulatorPresetId: 'gps_spoofing',
  },
  {
    id: 'S5',
    title: 'S5 · Awaria sensora typu Flatline (RN = 0)',
    category: 'Usterka sprzętowa / dryft',
    validationLayer: 'L1 / L2',
    expectedOutcome: 'Agent Analizy L1 wykrywa zerową wariancję RN=0 mimo poprawnego SIG/CERT → kwarantanna.',
    keyVariables: 'RN = 0.00, SIG=OK, CERT=OK, odchylenie od sąsiadów',
    simulatorPresetId: 'flatline_rn0',
  },
  {
    id: 'S6',
    title: 'S6 · Manipulacja historią WORM',
    category: 'Atak na warstwę audytową',
    validationLayer: 'WORM',
    expectedOutcome: 'Trigger SQL blokuje UPDATE/DELETE; verify_worm_chain() lokalizuje złamany blok SHA-256.',
    keyVariables: 'prev_hash ≠ hash(blok_n-1), alarm integralności WORM',
    simulatorPresetId: 'worm_tamper',
  },
  {
    id: 'S7',
    title: 'S7 · Epizod smogu zimowego (17:00–22:00)',
    category: 'Zjawisko fizyczne (niska emisja)',
    validationLayer: 'L2 / Meteo',
    expectedOutcome: 'Spójny wzrost na ≥ 3 stacjach (r > 0,7) przy słabym wietrze WIND → ostrzeżenie AQI, brak blokady ZT.',
    keyVariables: 'AQI↑, PM2.5/PM10↑, CORR > 0,70, WIND↓, TEMP↓',
    simulatorPresetId: 'coastal_smog_l1',
  },
];

export const THESIS_MODEL_VARIABLES: readonly ThesisModelVariable[] = [
  {
    symbol: 'AQI',
    name: 'Air Quality Index',
    unitOrDomain: '0–500 [pkt]',
    role: 'Środowiskowa',
    description: 'Znormalizowany indeks jakości powietrza wyliczany z podindeksów stężeń pyłów i gazów.',
  },
  {
    symbol: 'PM2.5',
    name: 'Pył zawieszony drobny',
    unitOrDomain: '0–500 [µg/m³]',
    role: 'Środowiskowa',
    description: 'Główny wskaźnik niskiej emisji grzewczej i transportowej w aglomeracji Pomorza.',
  },
  {
    symbol: 'PM10',
    name: 'Pył zawieszony grubszy (wspólny mianownik + inwariant null)',
    unitOrDomain: '0–600 [µg/m³] | null',
    role: 'Środowiskowa',
    description:
      'Wspólny mianownik porównawczy między stacjami GIOŚ/Airly i węzłami brzegowymi dla 5 miast Pomorza; brak pomiaru jest zapisywany jawnie jako null (nigdy 0, bez interpolacji w L1/L2).',
  },
  {
    symbol: 'TEMP',
    name: 'Temperatura powietrza',
    unitOrDomain: '-30..+45 [°C] | null',
    role: 'Środowiskowa',
    description: 'Zmienna kontekstu meteorologicznego różnicująca sezon grzewczy (zimowy) od letniego.',
  },
  {
    symbol: 'WIND',
    name: 'Prędkość wiatru',
    unitOrDomain: '0–35 [m/s] | null',
    role: 'Środowiskowa',
    description: 'Kluczowy parametr dyspersji zanieczyszczeń w pasie nadmorskim (Ustka → Trójmiasto).',
  },
  {
    symbol: 'CORR',
    name: 'Korelacja przestrzenna Pearsona (r)',
    unitOrDomain: '[-1,0 ; +1,0] | UNKNOWN',
    role: 'Statystyczna / L2',
    description:
      'Miara zbieżności trendu czasowego stacji względem sąsiadów oraz tła referencyjnego (próg r > 0,7); brak sąsiadów wymusza status UNKNOWN.',
  },
  {
    symbol: 'CHI2',
    name: 'Statystyka odchylenia χ²',
    unitOrDomain: '≥ 0 (bezwymiarowa)',
    role: 'Statystyczna / L2',
    description: 'Znormalizowana suma kwadratów residuów między odczytem węzła a estymacją przestrzenną L2.',
  },
  {
    symbol: 'RN',
    name: 'Wariancja krocząca / szum sensora',
    unitOrDomain: '≥ 0 [µg/m³]²',
    role: 'Statystyczna / L2',
    description: 'Wskaźnik zmienności w oknie próbek; RN = 0 sygnalizuje zamrożenie odczytu (awaria typu stuck-at / Flatline).',
  },
  {
    symbol: 'SIG',
    name: 'Status podpisu Ed25519 (RFC 8785)',
    unitOrDomain: '{OK, FAIL}',
    role: 'Kryptograficzna',
    description: 'Wynik weryfikacji kryptograficznej podpisu Ed25519 na kanonicznym buforze JSON RFC 8785 (JCS).',
  },
  {
    symbol: 'CERT',
    name: 'Status certyfikatu mTLS X.509',
    unitOrDomain: '{OK, REVOKED, EXPIRED, MISMATCH}',
    role: 'Kryptograficzna',
    description: 'Ocena ważności certyfikatu klienta mTLS, zgodności pola CN z ACL oraz statusu na liście CRL/OCSP.',
  },
];

export const THESIS_EVALUATION_TARGETS: readonly ThesisEvaluationTarget[] = [
  {
    metric: 'Precyzja detekcji (L1/L2)',
    acronym: 'Precision',
    targetCriterion: '> 0,90 (założenie przed eksperymentem)',
    definition:
      'Kryterium akceptacji (próg użyteczności, nie wynik pomiaru): klasyfikacja wstrzykniętych anomalii i ataków względem rzeczywistych skoków PM10.',
  },
  {
    metric: 'Czułość detekcji (L1/L2)',
    acronym: 'Recall',
    targetCriterion: '> 0,85 (założenie przed eksperymentem)',
    definition:
      'Kryterium akceptacji: skuteczność wykrywania ataków spoofingowych, replay, manipulacji i awarii sensorów (w tym stuck-at).',
  },
  {
    metric: 'Miara F1 (L1/L2)',
    acronym: 'F1-score',
    targetCriterion: '> 0,87 (założenie przed eksperymentem)',
    definition:
      'Kryterium akceptacji: średnia harmoniczna precyzji i czułości w ścieżce testowej Zero Trust L1/L2 względem ścieżki Baseline.',
  },
  {
    metric: 'Odsetek fałszywych alarmów',
    acronym: 'FPR',
    targetCriterion: '< 5% (założenie przed eksperymentem)',
    definition:
      'Kryterium akceptacji: odsetek fałszywych alarmów dla prawidłowych odczytów i rzeczywistych regionalnych skoków PM10.',
  },
  {
    metric: 'Automatyczne opóźnienie detekcji',
    acronym: 'DD / MTTD',
    targetCriterion: '< 10 s (wyłącznie potok automatyczny)',
    definition:
      'Kryterium akceptacji: czas od przyjęcia pakietu do wygenerowania alertu przez potok automatyczny — mierzony ściśle rozłącznie od czasu reakcji HitL.',
  },
  {
    metric: 'Czas reakcji operatorskiej',
    acronym: 'HitL',
    targetCriterion: 'Mierzony i raportowany osobno',
    definition:
      'Czas od wystawienia alertu do zarejestrowania podpisanej decyzji operatora w niemodyfikowalnym logu WORM (niełączony z DD/MTTD).',
  },
  {
    metric: 'Odrzucenie naruszeń integralności (L1)',
    acronym: 'L1 Integrity',
    targetCriterion: '100% (założenie przed eksperymentem)',
    definition:
      'Kryterium akceptacji: pełne odrzucenie pakietów ze sfałszowanym podpisem Ed25519, obcym certyfikatem mTLS lub przerwanym łańcuchem SHA-256.',
  },
];

export const THESIS_IEEE_BIBLIOGRAPHY: readonly ThesisBibliographyEntry[] = [
  {
    number: 1,
    topicTag: 'Zero Trust (ZTA)',
    citation:
      'S. Rose, O. Borchert, S. Mitchell, and S. Connelly, "Zero Trust Architecture," National Institute of Standards and Technology (NIST), Special Publication 800-207, Aug. 2020, doi: 10.6028/NIST.SP.800-207.',
  },
  {
    number: 2,
    topicTag: 'Design Science Research',
    citation:
      'A. R. Hevner, S. T. March, J. Park, and S. Ram, "Design Science in Information Systems Research," MIS Quarterly, vol. 28, no. 1, pp. 75–105, Mar. 2004.',
  },
  {
    number: 3,
    topicTag: 'DSR Methodology',
    citation:
      'K. Peffers, T. Tuunanen, M. A. Rothenberger, and S. Chatterjee, "A Design Science Research Methodology for Information Systems Research," Journal of Management Information Systems, vol. 24, no. 3, pp. 45–77, Dec. 2007.',
  },
  {
    number: 4,
    topicTag: 'Ed25519 Cryptography',
    citation:
      'D. J. Bernstein, N. Duif, T. Lange, P. Schwabe, and B.-Y. Yang, "High-speed high-security signatures," Journal of Cryptographic Engineering, vol. 2, no. 2, pp. 77–89, Sep. 2012.',
  },
  {
    number: 5,
    topicTag: 'RFC 8032 EdDSA',
    citation:
      'S. Josefsson and I. Liusvaara, "Edwards-Curve Digital Signature Algorithm (EdDSA)," Internet Engineering Task Force (IETF), RFC 8032, Jan. 2017.',
  },
  {
    number: 6,
    topicTag: 'TLS 1.3 & mTLS',
    citation:
      'E. Rescorla, "The Transport Layer Security (TLS) Protocol Version 1.3," Internet Engineering Task Force (IETF), RFC 8446, Aug. 2018.',
  },
  {
    number: 7,
    topicTag: 'Air Quality WHO',
    citation:
      'World Health Organization, "WHO Global Air Quality Guidelines: Particulate Matter (PM2.5 and PM10), Ozone, Nitrogen Dioxide, Sulfur Dioxide and Carbon Monoxide," Geneva: WHO, 2021.',
  },
  {
    number: 8,
    topicTag: 'EU Air Quality / GIOŚ',
    citation:
      'European Parliament and Council, "Directive (EU) 2024/2881 on ambient air quality and cleaner air for Europe (recast)," Official Journal of the European Union, Nov. 2024.',
  },
  {
    number: 9,
    topicTag: 'NIS2 Directive (Art. 21)',
    citation:
      'European Parliament and Council, "Directive (EU) 2022/2555 on measures for a high common level of cybersecurity across the Union (NIS2 Directive)," Official Journal of the European Union, Dec. 2022.',
  },
  {
    number: 10,
    topicTag: 'FDI Attacks in IoT',
    citation:
      'Y. Liu, P. Ning, and M. K. Reiter, "False Data Injection Attacks against State Estimation in Electric Power Grids," ACM Transactions on Information and System Security (TISSEC), vol. 14, no. 1, pp. 1–33, May 2011.',
  },
  {
    number: 11,
    topicTag: 'IoT Anomaly Detection',
    citation:
      'V. Chandola, A. Banerjee, and V. Kumar, "Anomaly Detection: A Survey," ACM Computing Surveys, vol. 41, no. 3, pp. 1–58, Jul. 2009.',
  },
  {
    number: 12,
    topicTag: 'Low-Cost AQI Sensors & PPP',
    citation:
      'N. Castell et al., "Can commercial low-cost sensor platforms contribute to air quality monitoring and exposure estimates?," Environment International, vol. 99, pp. 293–302, Feb. 2017.',
  },
  {
    number: 13,
    topicTag: 'GPS Spoofing Detection',
    citation:
      'M. L. Psiaki and T. E. Humphreys, "GNSS Spoofing and Detection," Proceedings of the IEEE, vol. 104, no. 6, pp. 1258–1270, Jun. 2016.',
  },
  {
    number: 14,
    topicTag: 'Zero Trust IoT / Smart City',
    citation:
      'S. Samaniego and R. Deters, "Zero-Trust Hierarchical Management in IoT," in Proc. IEEE International Congress on Internet of Things (ICIOT), San Francisco, CA, USA, Jul. 2018, pp. 88–95.',
  },
  {
    number: 15,
    topicTag: 'Immutable WORM Audit Logs',
    citation:
      'S. A. Crosby and D. S. Wallach, "Efficient Data Structures for Tamper-Evident Logging," in Proc. 18th USENIX Security Symposium, Montreal, Canada, Aug. 2009, pp. 317–334.',
  },
  {
    number: 16,
    topicTag: 'Multi-Agent Systems',
    citation:
      'M. Wooldridge, An Introduction to MultiAgent Systems, 2nd ed. Chichester, U.K.: John Wiley & Sons, 2009.',
  },
  {
    number: 17,
    topicTag: 'Human-in-the-Loop (HitL)',
    citation:
      'E. Mosqueira-Rey, E. Hernández-Pereira, D. Alonso-Ríos, J. Bobes-Bascarán, and Á. Fernández-Leal, "Human-in-the-loop machine learning: a state of the art," Artificial Intelligence Review, vol. 56, pp. 3005–3054, Apr. 2023.',
  },
  {
    number: 18,
    topicTag: 'JSON Canonicalization (JCS)',
    citation:
      'A. Rundgren, B. Jordan, and S. Erdtman, "JSON Canonicalization Scheme (JCS)," Internet Engineering Task Force (IETF), RFC 8785, Jun. 2020.',
  },
];

export function buildThesisConceptMarkdown(): string {
  const lines: string[] = [];
  lines.push(`# ${THESIS_META.title}`);
  lines.push(`**${THESIS_META.subtitle}**`);
  lines.push(`> ${THESIS_META.v0Banner}`);
  lines.push(`Miasta badawcze: ${THESIS_META.cities.join(', ')}`);
  lines.push('');
  lines.push('## Wkład autorski pracy (5 filarów innowacyjności)');
  for (const p of THESIS_INNOVATION_PILLARS) {
    lines.push(`${p.number}. **${p.title}** — ${p.summary}`);
  }
  lines.push('');
  lines.push('## 1. Wykaz skrótów i akronimów');
  lines.push('| Skrót | Rozwinięcie angielskie | Definicja i znaczenie w pracy |');
  lines.push('|---|---|---|');
  for (const a of THESIS_ABBREVIATIONS) {
    lines.push(`| ${a.acronym} | ${a.englishExpansion} | ${a.polishDefinition} |`);
  }
  lines.push('');
  lines.push('## 2. Pełna struktura pracy dyplomowej');
  lines.push(`Przepływ wywodu: ${THESIS_META.logicalFlow.join(' → ')}`);
  for (const ch of THESIS_CHAPTERS) {
    lines.push(`### ${ch.title}`);
    for (const sec of ch.sections) {
      lines.push(`- ${sec}`);
    }
  }
  lines.push('');
  lines.push('## 3. Pytania badawcze i hipotezy');
  lines.push('| ID | Pytanie badawcze | Hipoteza badawcza | Weryfikacja |');
  lines.push('|---|---|---|---|');
  for (const q of THESIS_RESEARCH_QUESTIONS) {
    lines.push(`| ${q.id} | ${q.question} | ${q.hypothesis} | ${q.verificationScenarios} |`);
  }
  lines.push('');
  lines.push('## 4. Tabele eksperymentalne (DSR, scenariusze S1–S7, zmienne i metryki)');
  lines.push('### Scenariusze testowe S1–S7');
  lines.push('| Scenariusz | Kategoria | Warstwa | Oczekiwany rezultat |');
  lines.push('|---|---|---|---|');
  for (const s of THESIS_SCENARIOS) {
    lines.push(`| ${s.title} | ${s.category} | ${s.validationLayer} | ${s.expectedOutcome} |`);
  }
  lines.push('');
  lines.push('### Kryteria ewaluacji artefaktu');
  for (const t of THESIS_EVALUATION_TARGETS) {
    lines.push(`- **${t.metric} (${t.acronym})**: ${t.targetCriterion} — ${t.definition}`);
  }
  lines.push('');
  lines.push(`> **Sformułowanie obronne wniosków środowiskowych:** ${THESIS_META.defensiveConclusion}`);
  lines.push('');
  lines.push('## 5. Bibliografia w standardzie IEEE');
  for (const b of THESIS_IEEE_BIBLIOGRAPHY) {
    lines.push(`[${b.number}] ${b.citation}`);
  }
  return lines.join('\n');
}
