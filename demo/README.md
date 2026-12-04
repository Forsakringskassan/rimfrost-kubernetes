# Demo notebooks

Interactive [Marimo](https://marimo.io) notebooks for exploring the Rimfrost system step by step.
Each notebook walks through a specific flow, one HTTP call or Kafka event at a time.

> **Note:** Each notebook is written to accompany the demo of the version in which its feature was introduced.
> They are not expected to remain fully runnable as the system evolves beyond that version.

## Prerequisites

**Cluster**

- minikube running with the full Rimfrost stack deployed
- Port-forwards active — run `./port-forward.sh` from the repo root

**Python**

Install Marimo with the required packages via `uv`:

```bash
uv tool install marimo --with kafka-python-ng --with httpx
```

**Ports expected**

| Service | Port |
|---------|------|
| workflow (handläggning) | 8888 |
| uppgiftslager (OUL) | 8889 |
| rtf-manuell | 8890 |
| bekräftabeslut | 8891 |
| rtf-manuell-komplettering | 8899 |
| identitet-prenumeration | 8901 |
| handlaggning-svc | 8902 |
| Kafka bootstrap | 9094 |

## Running a notebook

```bash
marimo run demo/<version>/<notebook>.py
```

Open in edit mode to inspect or modify:

```bash
marimo edit demo/<version>/<notebook>.py
```

## Available demos

| Version | Notebook | Description |
|---------|----------|-------------|
| 1.3 | `demo/1_3/komplettering-identitet-uppdatering.py` | Komplettering flow triggered by an external identity update (`IdentitetUppdateradEvent`) — full end-to-end from yrkande creation to auto-resolved kompletteringsuppgift |
| 1.4 | `demo/1_4/rtf-maskinell-handlaggning-instance-base-url.py` | RTF maskinell regelkörning — shows `data.handlaggningInstanceBaseUrl` in the `RegelRequestMessage` published to `rtf-maskinell-requests` |

See the [Marimo documentation](https://docs.marimo.io) for more information.
