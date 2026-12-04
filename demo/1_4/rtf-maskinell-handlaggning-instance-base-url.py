# Demo: RTF maskinell — handlaggningInstanceBaseUrl
#
# Launch:
#   marimo run demo/1_4/rtf-maskinell-handlaggning-instance-base-url.py
#
# See demo/README.md for prerequisites and setup instructions.

import marimo

__generated_with = "0.25.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _():
    import httpx
    import json
    import time
    import uuid as uuid_module

    return httpx, json, time, uuid_module


@app.cell
def _(mo):
    mo.md(r"""
    # Demo: Rätt till försäkring — maskinell regelkörning

    - Ett yrkande skapas via `POST /yrkande`.
    - Workflow-tjänsten skapar en handläggning och skickar ett `HandlaggningRequestMessage` till VAH via Kafka.
    - VAH initierar maskinell regelkörning och skickar ett `RegelRequestMessage` till `rtf-maskinell-requests`.
    - Meddelandet innehåller `data.handlaggningInstanceBaseUrl` — en URL som RTF-tjänsten
      använder för att hämta handläggningsinformation. Det är detta fält som demonstreras.

    **Förutsättningar:** minikube körs och port-forwards är aktiva (`./port-forward.sh`).
    """)
    return


@app.cell
def _(mo):
    HANDLAGGNING_BASE_URL = "http://localhost:8888"
    KAFKA_BOOTSTRAP       = "localhost:9094"
    KAFKA_TOPIC_REQUESTS  = "rtf-maskinell-requests"

    ERBJUDANDE_ID      = "7d4a6c38-348b-4f46-9278-b1bfeabc0353"
    INDIVID_PNR        = "19900101-9999"
    IDTYP_PERSONNUMMER = "c5f2e2b4-9143-4160-8f4b-30c172f0ac05"
    YRKANDE_ROLL_ID    = "80f5f41f-9e55-4fc2-a076-ad5a651e0a9d"
    YRKANDESTATUS_ID   = "e27da561-a8db-4513-8272-ef652b097b16"
    ERSATTNINGSTYP_ID  = "dee75df2-a6e0-493d-8314-ec4c37b96f9c"
    HANDLAGGARE_TYP_ID = "116759e4-18fd-4209-849c-90abbd257d22"
    HANDLAGGARE_VARDE  = "3f439f0d-a915-42cb-ba8f-6a4170c6011f"
    AUTH               = f"Bearer {HANDLAGGARE_TYP_ID}:{HANDLAGGARE_VARDE}"

    mo.md(f"""
    **Konfiguration laddad**

    | Tjänst | URL |
    |--------|-----|
    | workflow (handläggning) | `{HANDLAGGNING_BASE_URL}` |
    | Kafka bootstrap | `{KAFKA_BOOTSTRAP}` |
    | Kafka topic (requests) | `{KAFKA_TOPIC_REQUESTS}` |
    """)
    return (
        AUTH,
        ERBJUDANDE_ID,
        ERSATTNINGSTYP_ID,
        HANDLAGGARE_TYP_ID,
        HANDLAGGARE_VARDE,
        HANDLAGGNING_BASE_URL,
        IDTYP_PERSONNUMMER,
        INDIVID_PNR,
        KAFKA_BOOTSTRAP,
        KAFKA_TOPIC_REQUESTS,
        YRKANDESTATUS_ID,
        YRKANDE_ROLL_ID,
    )


@app.cell
def _(mo):
    mo.md("""
    ---
    ## Hälsokontroll
    """)
    return


@app.cell
def _(mo):
    kubectl_btn = mo.ui.run_button(label="▶ kubectl get pods")
    return (kubectl_btn,)


@app.cell
def _(kubectl_btn, mo):
    import subprocess as _sp2
    mo.stop(not kubectl_btn.value, kubectl_btn)

    _cmd = ["kubectl", "get", "pods"]
    _result = _sp2.run(_cmd, capture_output=True, text=True, timeout=10)
    mo.output.replace(mo.vstack([
        mo.md(f"```\n$ {' '.join(_cmd)}\n```"),
        mo.md(f"```\n{_result.stdout or _result.stderr}\n```"),
        kubectl_btn,
    ]))
    return


@app.cell
def _(json, mo):
    def _as_json(body):
        """Return body as a parsed dict/list, or None if not JSON."""
        if isinstance(body, (dict, list)):
            return body
        if isinstance(body, str):
            try:
                return json.loads(body)
            except Exception:
                pass
        return None

    def _fmt_req_body(body):
        if body is None:
            return mo.md("_ingen body_")
        parsed = _as_json(body)
        if parsed is not None:
            return mo.json(parsed)
        return mo.md(f"```\n{str(body)[:2000]}\n```")

    def _fmt_resp_body(body):
        if body is None:
            return mo.md("_tom body_")
        parsed = _as_json(body)
        if parsed is not None:
            return mo.json(parsed)
        s = str(body).strip()
        return mo.md(f"```\n{s[:2000]}\n```") if s else mo.md("_tom body_")

    def req_resp_accordion(label, method, url, req_body, resp_status, resp_body, req_headers=None):
        """Render an accordion showing the full HTTP request and response."""
        _header_items = [mo.md(f"**Request:** `{method} {url}`")]
        if req_headers:
            _headers_md = "\n".join(f"- `{k}: {v}`" for k, v in req_headers.items())
            _header_items.append(mo.md(f"**Headers:**\n{_headers_md}"))
        return mo.accordion({label: mo.vstack([
            *_header_items,
            _fmt_req_body(req_body),
            mo.md(f"**Response:** HTTP {resp_status}"),
            _fmt_resp_body(resp_body),
        ])})

    return (req_resp_accordion,)


@app.cell
def _(mo):
    mo.md("""
    ---
    ## Nollställ OUL-databasen

    Tömmer `operativt_uppgiftslager.uppgift` via `kubectl exec` — samma som
    `resetOulDatabase()` i IT-testerna. Kör detta innan varje demo-körning för
    att undvika att gamla uppgifter från tidigare körningar stör resultaten.
    """)
    return


@app.cell
def _(mo):
    reset_btn = mo.ui.run_button(label="▶ Nollställ OUL-databasen")
    return (reset_btn,)


@app.cell
def _(mo, reset_btn):
    import subprocess as _subp
    mo.stop(not reset_btn.value, reset_btn)

    _pg_pod = "rimfrost-k8s-postgresql-0"
    _cmd = [
        "kubectl", "exec", _pg_pod, "--",
        "/bin/sh", "-c",
        "PGPASSWORD=rimfrost-test psql -h 127.0.0.1 -U rimfrost-test -d rimfrost-test"
        " -c 'TRUNCATE TABLE operativt_uppgiftslager.uppgift CASCADE'",
    ]
    try:
        _proc = _subp.run(_cmd, capture_output=True, text=True, timeout=30)
        if _proc.returncode == 0:
            mo.output.replace(mo.vstack([mo.md("✅ OUL-databasen nollställd"), reset_btn]))
        else:
            mo.output.replace(mo.vstack([
                mo.md(f"❌ Misslyckades (exit {_proc.returncode})\n\n```\n{_proc.stdout}{_proc.stderr}\n```"),
                reset_btn,
            ]))
    except Exception as _e:
        mo.output.replace(mo.vstack([mo.md(f"❌ Fel: {_e}"), reset_btn]))
    return


@app.cell
def _(mo):
    _DIAGRAM = """sequenceDiagram
        participant Kund
        participant Workflow
        participant handlaggning
        participant VAH
        participant RTF_regel_maskinell

        Kund ->> Workflow: POST /yrkande (erbjudandeId, yrkandeFrom/To, individYrkandeRoller)
        note over Workflow: Skapa nytt yrkande och handläggning
        Workflow ->> handlaggning: PUT /handlaggning/{handlaggningId}
        handlaggning -->> Workflow: (handläggning inkl. yrkande)
        Workflow ->> VAH: Kafka: HandlaggningRequestMessage(handlaggningId)
        Workflow -->> Kund: (handlaggning inkl. yrkande)
        note over VAH: Initiera maskinell regelkörning
        VAH ->> RTF_regel_maskinell: Kafka: RegelRequestMessage(handlaggningId, aktivitetId, handlaggningInstanceBaseUrl)
    """
    mo.vstack([
        mo.md("---\n## Steg 1–2 — Skapa yrkande och observera RegelRequestMessage"),
        mo.accordion({"Sekvensdiagram": mo.mermaid(_DIAGRAM)}),
    ])
    return


@app.cell
def _(mo):
    mo.md("""
    ### Steg 1 — POST /yrkande

    Skapar ett nytt yrkande och en handläggning. Workflow-tjänsten returnerar `handlaggning.id`
    som används i Steg 2 för att filtrera Kafka-meddelandet.
    """)
    return


@app.cell
def _(mo):
    steg1_btn = mo.ui.run_button(label="▶ Steg 1: POST /yrkande")
    return (steg1_btn,)


@app.cell
def _(
    AUTH,
    ERBJUDANDE_ID,
    ERSATTNINGSTYP_ID,
    HANDLAGGNING_BASE_URL,
    IDTYP_PERSONNUMMER,
    INDIVID_PNR,
    YRKANDESTATUS_ID,
    YRKANDE_ROLL_ID,
    json,
    httpx,
    mo,
    req_resp_accordion,
    steg1_btn,
    uuid_module,
):
    mo.stop(not steg1_btn.value, steg1_btn)

    _url = f"{HANDLAGGNING_BASE_URL}/yrkande"
    _ersattning_data = json.dumps({
        "id": str(uuid_module.uuid4()),
        "version": 1,
        "ersattningstyp": {"id": ERSATTNINGSTYP_ID, "namn": "HUNDBIDRAG"},
        "omfattningProcent": 100,
        "belopp": 40000,
        "berakningsgrund": 0,
        "beslutsutfall": "FU",
        "from": "2025-12-24",
        "tom": "2025-12-25",
        "yrkandeStatus": YRKANDESTATUS_ID,
    })
    _body = {
        "ingangtypId": ERBJUDANDE_ID,
        "yrkandeFrom": "2025-12-24T00:00:00+01:00",
        "yrkandeTom": "2025-12-25T00:00:00+01:00",
        "rollerIYrkande": [
            {
                "individ": {
                    "typId": IDTYP_PERSONNUMMER,
                    "varde": INDIVID_PNR,
                },
                "yrkandeRollId": YRKANDE_ROLL_ID,
            }
        ],
        "sakfragorStallningstaganden": [
            {
                "objektTypId": "ERSATTNING",
                "data": _ersattning_data,
            }
        ],
        "handlaggningspecifikationId": str(uuid_module.uuid4()),
        "avsiktsId": str(uuid_module.uuid4()),
        "replyTo": "handlaggning-done",
    }
    _headers = {"Authorization": AUTH, "Content-Type": "application/json"}

    try:
        _resp = httpx.post(_url, json=_body, headers=_headers, timeout=15)
        _resp_json = _resp.json() if _resp.content else None
        handlaggning_id = (
            _resp_json.get("handlaggning", {}).get("id")
            if isinstance(_resp_json, dict) else None
        )
        _items = [
            req_resp_accordion(
                f"POST /yrkande → HTTP {_resp.status_code}",
                "POST", _url, _body, _resp.status_code, _resp_json,
                req_headers=_headers,
            ),
        ]
        if handlaggning_id:
            _items.insert(0, mo.md(f"✅ Yrkande skapat\n\n**`handlaggning.id`:** `{handlaggning_id}`"))
        else:
            _items.insert(0, mo.md(f"⚠️ Svar mottaget (HTTP {_resp.status_code}) men `handlaggning.id` kunde inte läsas"))
        _items.append(steg1_btn)
        mo.output.replace(mo.vstack(_items))
    except Exception as _e:
        handlaggning_id = None
        mo.output.replace(mo.vstack([mo.md(f"❌ Fel: {_e}"), steg1_btn]))
    return (handlaggning_id,)


@app.cell
def _(mo):
    mo.md("""
    ### Steg 2 — Observera RegelRequestMessage på Kafka

    Läser från `rtf-maskinell-requests` från början och filtrerar på det `handlaggningId`
    som skapades i Steg 1. Fältet **`data.handlaggningInstanceBaseUrl`** lyfts fram — det
    är den URL som RTF-tjänsten använder för att hämta handläggningsinformation.
    """)
    return


@app.cell
def _(mo):
    steg2_btn = mo.ui.run_button(label="▶ Steg 2: Hämta RegelRequestMessage från Kafka")
    return (steg2_btn,)


@app.cell
def _(
    KAFKA_BOOTSTRAP,
    KAFKA_TOPIC_REQUESTS,
    handlaggning_id,
    json,
    mo,
    steg2_btn,
    time,
):
    mo.stop(not steg2_btn.value, steg2_btn)
    mo.stop(handlaggning_id is None, mo.md("⚠️ Kör Steg 1 först."))

    from kafka import KafkaConsumer as _KafkaConsumer
    from kafka import TopicPartition as _TopicPartition

    try:
        _consumer = _KafkaConsumer(
            bootstrap_servers=KAFKA_BOOTSTRAP,
            auto_offset_reset="earliest",
            enable_auto_commit=False,
            value_deserializer=lambda b: json.loads(b.decode("utf-8")) if b else None,
            consumer_timeout_ms=30_000,
        )
        _partitions = _consumer.partitions_for_topic(KAFKA_TOPIC_REQUESTS) or {0}
        _tps = [_TopicPartition(KAFKA_TOPIC_REQUESTS, p) for p in _partitions]
        _consumer.assign(_tps)
        _consumer.seek_to_beginning(*_tps)

        _found = None
        _attempts = 0
        for _msg in _consumer:
            _attempts += 1
            _val = _msg.value or {}
            if isinstance(_val, dict) and _val.get("data", {}).get("handlaggningId") == handlaggning_id:
                _found = _val
                break
            if _attempts >= 500:
                break
        _consumer.close()

        if _found is not None:
            _base_url = _found.get("data", {}).get("handlaggningInstanceBaseUrl", "_(saknas)_")
            _items = [
                mo.md(
                    f"✅ Meddelande mottaget\n\n"
                    f"**`data.handlaggningInstanceBaseUrl`:** `{_base_url}`"
                ),
                mo.md("**Kafka: RegelRequestMessage**"),
                mo.json(_found),
            ]
        else:
            _items = [
                mo.md(f"⚠️ Inget meddelande hittades för `handlaggningId={handlaggning_id}` efter {_attempts} meddelanden."),
                steg2_btn,
            ]
    except Exception as _e:
        _items = [
            mo.md(f"❌ Kafka-anslutning misslyckades: `{_e}`\n\nKontrollera att port-forwards är aktiva (`./port-forward.sh`)."),
            steg2_btn,
        ]

    mo.output.replace(mo.vstack(_items))
    return


@app.cell
def _(mo):
    mo.md("""
    ---
    ## ✅ Flödet klart

    Demonstrationen visar:

    - `POST /yrkande` skapar ett yrkande och en handläggning i workflow-tjänsten.
    - Workflow skickar ett `HandlaggningRequestMessage` via Kafka till VAH.
    - VAH initierar maskinell regelkörning och publicerar ett `RegelRequestMessage`
      på topic `rtf-maskinell-requests`.
    - Meddelandet innehåller `data.handlaggningInstanceBaseUrl` — en callback-URL
      som RTF-tjänsten använder för att hämta handläggningsinformation utan att
      behöva känna till tjänstens interna adress i förväg.
    """)
    return
