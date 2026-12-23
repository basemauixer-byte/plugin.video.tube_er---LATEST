# | TUBE.ER | — YATSE / ZMRD|HAUS CONNECT

> Konfigurace audio mostu pro Kodi, Yatse a rozšíření Chrome.

| Komponenta | Verze / hodnota |
| --- | --- |
| TUBE.ER | 11.01.24 |
| TUBEHAUS | 2.9.0 |
| ZMRD\|HAUS CONNECT (Chrome) | 0.4.0 |
| TUBEHAUS server | `https://yt.south-fork.uk` |
| Kodi — LAN IPv4 | `192.168.200.100` |
| Kodi — HTTP / JSON-RPC | `8077` |
| TUBE.ER — Audio Gateway | `18765` |
| LAN | `192.168.200.0/23` |

---

## 1. PRINCIP FUNGOVÁNÍ

TUBE.ER umožňuje přehrávat hudbu z TUBEHAUS přímo v Kodi nebo prostřednictvím audio mostu na jiném zařízení, například v interním přehrávači Yatse.

Podporované režimy:

- **LOCAL** — přehrávání pouze v Kodi, bez externího audio mostu.
- **HTTP / LAN** — přehrávání na zařízeních v místní síti.
- **HTTP / WIREGUARD** — vzdálené přehrávání přes VPN.
- **HTTPS / HAPROXY** — vzdálené přehrávání přes reverzní proxy.
- **HTTP + HTTPS** — současná dostupnost obou adres.

Audio most využívá existující službu TUBE.ER. Není nutné instalovat další Docker kontejner ani samostatnou aplikaci. Audio se nepřekódovává a skladby se nestahují předem.

Port JSON-RPC je nezávislý na portu audio mostu. JSON-RPC slouží k ovládání Kodi, audio most poskytuje zvukové streamy.

## 2. KONFIGURACE ADDONU

V nastavení TUBE.ER otevři sekci **YATSE / CONNECT**.

### 2.1 LOCAL — pouze přehrávání v Kodi

| Nastavení | Hodnota |
| --- | --- |
| HTTP(S) AUDIO MOST | OFF |
| HLAVNÍ ADRESA AUDIO | prázdná / nepoužívá se |
| DRUHÁ ADRESA AUDIO | prázdná / nepoužívá se |
| ADRESA PRO NASLOUCHÁNÍ (IPv4) | `127.0.0.1` |
| PORT AUDIO MOSTU | `18765` (nepoužívá se) |

Chrome CONNECT nadále funguje přes JSON-RPC. Kodi používá vlastní lokální resource proxy. Audio most pro ostatní zařízení není spuštěn; Yatse na telefonu nemůže přehrávat streamy odkazující na Kodi loopback (`127.0.0.1`).

### 2.2 HTTP — LAN / WIREGUARD

| Nastavení | Hodnota |
| --- | --- |
| HTTP(S) AUDIO MOST | ON |
| HLAVNÍ ADRESA AUDIO | `http://192.168.200.100:18765` |
| DRUHÁ ADRESA AUDIO | prázdná |
| ADRESA PRO NASLOUCHÁNÍ (IPv4) | `192.168.200.100` |
| PORT AUDIO MOSTU | `18765` |

Vhodné pro přístup z domácí sítě i přes WireGuard provozovaný na OPNsense. HAProxy ani veřejná DNS adresa nejsou potřeba.

HTTP adresa musí obsahovat konkrétní privátní IPv4 adresu (RFC1918 nebo loopback), která odpovídá adrese naslouchání, a stejný port jako audio most. Pro přístup z jiného zařízení nepoužívej loopback.

### 2.3 HTTPS — HAPROXY

| Nastavení | Hodnota |
| --- | --- |
| HTTP(S) AUDIO MOST | ON |
| HLAVNÍ ADRESA AUDIO | `https://kodi.south-fork.uk` |
| DRUHÁ ADRESA AUDIO | prázdná |
| ADRESA PRO NASLOUCHÁNÍ (IPv4) | `192.168.200.100` |
| PORT AUDIO MOSTU | `18765` |

`kodi.south-fork.uk` je příklad subdomény. Nahraď ji skutečnou adresou nakonfigurovanou v HAProxy a DNS. HTTPS ukončuje HAProxy, který předává požadavky na HTTP backend audio mostu.

Pokud by reverzní proxy běžela přímo na stejném stroji jako Kodi, bylo by možné použít pro naslouchání také loopback. Pro HAProxy na OPNsense použij LAN adresu Kodi.

### 2.4 HTTP + HTTPS — kombinovaný režim (doporučeno)

| Nastavení | Hodnota |
| --- | --- |
| HTTP(S) AUDIO MOST | ON |
| HLAVNÍ ADRESA AUDIO | `http://192.168.200.100:18765` |
| DRUHÁ ADRESA AUDIO | `https://kodi.south-fork.uk` |
| ADRESA PRO NASLOUCHÁNÍ (IPv4) | `192.168.200.100` |
| PORT AUDIO MOSTU | `18765` |

Obě adresy využívají jediný audio most a stejný podpisový klíč. V Yatse budou dostupné samostatné složky pro HTTP a HTTPS. Pořadí adres lze obrátit.

**Důležité:** Přenos fronty z Chrome do Kodi využívá hlavní adresu. Je proto vhodné nastavit HTTP jako hlavní adresu, aby lokální přehrávání nebylo závislé na HAProxy. Při použití HTTPS jako hlavní adresy musí být tato adresa dostupná také ze samotného Kodi (např. pomocí split DNS).

Druhá adresa je volitelná a musí mít opačné schéma než hlavní adresa — jedna HTTP, druhá HTTPS. Zadávej pouze základní adresu (origin), nikoli cestu `/tubeer-audio/`, přihlašovací údaje nebo parametry URL.

Při neplatné konfiguraci se externí audio most nespustí; Kodi CONNECT může nadále používat lokální proxy.

## 3. YATSE — PŘEHRÁVÁNÍ NA TELEFONU

V Yatse otevři:

```text
Add-ons
└── TUBE.ER
    └── HUDBA : YATSE / CONNECT
        ├── HTTP / LAN / WIREGUARD
        └── HTTPS / REVERZNÍ PROXY
```

Pokud jsou nastaveny obě adresy, vyber odpovídající způsob připojení. Při jediné adrese se mezilehlá nabídka nezobrazuje.

Pod každým režimem jsou dostupné stejné playlisty, oblíbené skladby, hudební feed a žebříčky účtu používaného addonem. Pro poslech v telefonu vyber v Yatse **Local device** (místní zařízení).

> Přehrávání prostřednictvím interního přehrávače Yatse je experimentální. Yatse negarantuje podporu streamování ze všech Kodi addonů; plná kompatibilita včetně přenosu fronty a pozice musí být ověřena na konkrétním zařízení.

## 4. WIREGUARD / OPNSENSE

WireGuard běží na OPNsense. Do konfigurace addonu proto patří LAN IP Kodi, nikoli IP tunelu.

Na telefonu musí WireGuard směrovat provoz do LAN, například:

```ini
AllowedIPs = 192.168.200.0/23
```

Pokud již konfigurace obsahuje jiné potřebné sítě nebo full-tunnel trasu, zachovej je. Na OPNsense povol autorizovaným WireGuard klientům přístup:

| Protokol | Cíl | Port | Účel |
| --- | --- | --- | --- |
| TCP | `192.168.200.100` | `8077` | Kodi HTTP / JSON-RPC |
| TCP | `192.168.200.100` | `18765` | TUBE.ER Audio Gateway |

Stejné porty musí být dostupné z důvěryhodné LAN, pokud se používá lokální přístup. Není nutné vytvářet WAN port forward. WireGuard šifruje provoz v tunelu; HTTP na samotné LAN šifrované není.

## 5. HAPROXY / HTTPS

### 5.1 Backendy

| Backend | Cílová adresa | Účel |
| --- | --- | --- |
| `KODI_WEB` | `192.168.200.100:8077` | Kodi web / JSON-RPC |
| `KODI_AUDIO` | `192.168.200.100:18765` | Audio Gateway |

Na HTTPS frontendu pro příslušnou Kodi subdoménu přidej podmínku pro cestu audio mostu. Příklad HAProxy syntaxe:

```haproxy
acl tubeer_audio path_beg /tubeer-audio/
use_backend KODI_AUDIO if tubeer_audio
```

Na sdíleném frontendu omez pravidlo také na konkrétní hostname Kodi, aby nepřesměrovávalo požadavky jiných služeb. Ostatní povolené požadavky na daný Kodi host směruj do `KODI_WEB`.

Příklad audio backendu:

```haproxy
backend KODI_AUDIO
    mode http
    timeout server 120s
    server KODI_AUDIO 192.168.200.100:18765
```

Na OPNsense nakonfiguruj odpovídající DNS, TLS certifikát a HTTPS frontend. Uvedené fragmenty nejsou kompletní konfigurací HAProxy.

### 5.2 Zabezpečení

- Port `18765` povol pouze HAProxy a autorizovaným LAN / WireGuard klientům. Nevystavuj jej přímo do WAN.
- JSON-RPC chraň uživatelským jménem a silným heslem. Pro vzdálené ovládání preferuj WireGuard; samotné HTTPS neřeší všechna rizika veřejného Kodi API.
- Porty `9090` (JSON-RPC TCP/WebSocket) a `9777` (EventServer) nevystavuj do internetu.
- Audio odkazy jsou podepsány HMAC-SHA256 a fungují jako dočasné přístupové klíče. Nezveřejňuj je a pokud možno nezapisuj celé cesty audio požadavků do access logu HAProxy.
- Odkazy mají platnost nejvýše 24 hodin a restart služby je zneplatní.

## 6. VÍCE INSTANCÍ KODI

Každý přehrávač může mít vlastní JSON-RPC port a vlastní konfiguraci audio mostu.

- Různé IP adresy: stejný audio port `18765` je možný.
- Stejná IP adresa: každá instance potřebuje vlastní port audio mostu.
- Při použití HAProxy zvol pro jednotlivá Kodi samostatné hostname a odpovídající backendy.
- Při změně audio portu uprav také HTTP adresu v nastavení addonu, firewall a případně HAProxy.

## 7. AKTUALIZACE A RESTART

1. Nainstaluj TUBE.ER 11.01.24 nebo novější kompatibilní verzi.
2. Nastav požadovaný režim audio mostu.
3. Restartuj Kodi po aktualizaci nebo změně konfigurace.
4. Znovu vytvoř přehrávací frontu v Chrome, Kodi nebo Yatse. Staré podepsané odkazy mohou být neplatné.

Chrome rozšíření ZMRD|HAUS CONNECT 0.4.0 není kvůli této aktualizaci nutné měnit.

## 8. DIAGNOSTIKA A OMEZENÍ

Pokud nelze přehrávat hudbu mimo Kodi, ověř správnou bind adresu, dostupnost portu audio mostu, zvolenou HTTP/HTTPS adresu a firewall. Při HTTPS zkontroluj také směrování `/tubeer-audio/` do správného backendu. Po restartu nebo vypršení platnosti odkazu načti playlist znovu.

Aktuální audio most vyžaduje dostupný M4A audio stream. Lokální a vzdálené přehrávání nevyžaduje další audio procesor na straně Chrome při použití Kodi CONNECT.

Ve verzi 11.01.24 byly ověřeny konfigurace HTTP, HTTPS, obě adresy současně a vypnutý most, podepisování odkazů, HTTP GET/HEAD/Range a zachování vybraného režimu v hudební nabídce. Živý test přes konkrétní HAProxy, WireGuard a Yatse nebyl při vydání ověřen.
