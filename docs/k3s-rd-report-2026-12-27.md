# Raport dowodowy — self-managed on-premise k3s R&D

Data: 27 grudnia 2026  
Właściciel: Rafał Stępkowski  
Zakres: własne środowisko R&D, nie produkcja kliencka, bez SLA.
Wersja raportu: 27 grudnia 2026. Poprzedni push: `2007b43..7d90541`. Ta wersja raportu została zmieniona po poprzednim pushu i jest objęta commitem, w którym występuje ten plik; hash commita sprawdź w historii Git dla tego pliku.

## Bezpieczne brzmienie do CV

Summary:

> MLOps/LLMOps-focused platform engineer with hands-on experience building and operating a self-managed on-premise k3s R&D environment.

Bullet projektowy:

> Built and operate a single-node, self-managed on-premise k3s R&D environment for the AQI telemetry service, running two application replicas with Prometheus and Grafana monitoring, RBAC and default-deny NetworkPolicies, and tested failed-rollout rollback and application restore.

Backup inventory includes the k3s server token, stored with mode 600; the token value is not included in the report. Token checksum, if needed, stays inside the encrypted inventory, not in the report.

## Tabela dowodów

| Obszar | Status | Dowód | Ograniczenie |
|---|---|---|---|
| Kubernetes | wdrożone, przetestowane | k3s v1.37.4, 1 nod Ready, AQI 2 repliki Running, health 200 | Jeden nod, brak odporności na awarię maszyny |
| Samonaprawianie | przetestowane | Usunięty pod, powrót do 2 replik w około 11 s | Dowodzi kontrolera, nie wysokiej dostępności |
| Rollback | przetestowane | Błędny obraz ErrImageNeverPull, stare repliki działały, rollout undo przeszedł | Nowa wersja nigdy nie obsługiwała ruchu |
| Monitoring | wdrożone, przetestowane dostarczenie do lokalnego webhooka | Prometheus, Grafana, Alertmanager, operator, kube-state-metrics, node-exporter, PVC 10 Gi, alerty AQI załadowane, metryka replik = 2, lokalny webhook w namespace monitoring, send_resolved: true, alert AqiWebhookTest odebrany jako firing i resolved | Kanał operatora e-mail albo komunikator nadal nieskonfigurowany |
| Backup | wdrożone, zaszyfrowane, kopia poza dyskiem | SQLite 38 MB, manifesty, wartości Helm, SHA256SUMS, token k3s w backupie z uprawnieniami 600, archiwum GPG AES256 12M, test deszyfrowania EXIT 0, lista 6 plików, checksum po transferze zgodny między urządzeniami | Pełny restore klastra nadal nieprzetestowany |
| Restore aplikacji | przetestowane | Namespace aqi-restore, rollout 11,571 s, health ok, namespace usunięty | Czas ponownego wdrożenia aplikacji, nie RTO; nie disaster recovery klastra |
| RBAC | przetestowane | ServiceAccount bez automount tokenu, rola readonly, get pods = yes, delete pods = no | Zakres jednego namespace |
| Dashboard | wdrożone | Dashboard AQI API załadowany przez sidecar, reload 200 OK, panele replik, restartów, CPU i pamięci, notatka reakcji | Zrzut z zakresem czasu alertu do dołączenia osobno |
| NetworkPolicy | przetestowane | Default-deny, pod testowy aqi-api-5c4494d96f-7k8gr z etykietą app=aqi-api, DNS działa, GIOŚ HTTPS 200, HTTP 80 zablokowany, ruch wewnętrzny do Grafany zablokowany | Standardowe Kubernetes NetworkPolicies, nie Cilium |
| Repozytorium / push | wykonane | Push 2007b43..7d90541 main -> main, skan manifestów i Dockerfile bez trafień | Skan historii Git i pozostałych plików repozytorium nadal do wykonania |
| Dane AQI | przetestowane | Słupsk MISSING_MEASUREMENT, pm10_ug_m3 = null, mediana sąsiadów 4,7 µg/m³ | Brak pomiaru nie jest zerem |

## Czego nie twierdzić

- Nie: operating production on-premise Kubernetes w sensie klienckim.
- Nie: SLA, użytkownicy klienccy, wysoka dostępność.
- Nie: disaster recovery całego klastra.
- Nie: RTO 11,571 s.
- Nie: Cilium bez osobnego dowodu.
- Nie: MLflow, GPU, ArgoCD bez realnego użycia.
- Nie: alerty dostarczane do operatora.

## Otwarte braki

1. Pełny restore klastra z SQLite i tokena w środowisku testowym.
2. Kanał operatora e-mail albo komunikator, osobno od lokalnego webhooka.
3. Zrzut dashboardu z zakresem czasu alertu.
4. Skan sekretów historii Git i pozostałych plików repozytorium.

## Słowniczek

- k3s: lekka dystrybucja Kubernetes.
- R&D: badania i rozwój, własne środowisko operacyjne.
- SLA: umowny poziom dostępności usługi.
- Rollback: cofnięcie wdrożenia.
- RBAC: uprawnienia użytkowników i usług.
- NetworkPolicy: reguły ruchu sieciowego podów.
- Default-deny: domyślnie blokuj, dopuszczaj wyjątki.
- Receiver: odbiorca alertu z Alertmanagera; w tym środowisku lokalny webhook.
- RTO: czas odtworzenia po awarii.
- Disaster recovery: odtworzenie całego środowiska po poważnej awarii.

## Uzupełnienie 27 grudnia 2026 — ograniczenia i dowody

### Backup
- Archiwum GPG AES256: k3s-aqi-backup-20261227.tar.gz.gpg, 12M.
- Test deszyfrowania: EXIT 0, lista 6 plików.
- Checksum po transferze na MacBook: cdd5c7a3fc40b032a4317050730c2920c7cd73f1fbf064157e0bd238454bacbf, zgodny z Kubuntu.
- Ograniczenie: kopia poza dyskiem istnieje, pełny restore klastra nadal nieprzetestowany.

### Receiver
- Lokalny webhook w namespace monitoring, send_resolved true.
- Alert AqiWebhookTest: firing i resolved odebrane przez webhook.
- Ograniczenie: webhook dowodzi dostarczenia do endpointu; kanał operatora e-mail/komunikator nie jest jeszcze skonfigurowany.

### Dashboard
- Dashboard AQI API załadowany przez sidecar Grafany, reload 200 OK, health database ok.
- Panele: dostępne repliki, restarty, CPU, pamięć.
- Notatka reakcji: firing odebrany przez webhook, sprawdzono log i dashboard, resolved odebrany po zakończeniu alertu.
- Ograniczenie: zrzut dashboardu z zakresem czasu alertu do dołączenia osobno.

### NetworkPolicy
- Pod testowy: aqi-api-5c4494d96f-7k8gr, etykieta app=aqi-api.
- DNS działa, GIOŚ HTTPS 200, HTTP 80 zablokowany, ruch wewnętrzny do Grafany zablokowany.
- Ograniczenie: standardowe Kubernetes NetworkPolicies, nie Cilium.

### Push
- Skan sekretów manifestów i Dockerfile: NO_SECRET_MATCH.
- Push: 2007b43..7d90541 main -> main.
- Ograniczenie: skan historii Git i pozostałych plików repozytorium do wykonania; skan manifestów i Dockerfile bez trafień.
