# Founder Sales Investigation

Ask Hermes Agent why sales changed from one day to the next. Hermes calls two read-only Python tools through the Model Context Protocol (MCP), then uses the returned store and campaign metrics to explain the change and suggest what to check next.

The demo uses one Hermes agent and a synthetic dataset. Slack, separate specialist agents, and live store and ad integrations are future extensions.

## Files

| File | Purpose |
| --- | --- |
| `demo.py` | Runs the standalone sales comparison and supplies the data functions used by both tools. |
| `server.py` | Exposes the Python functions as MCP tools over stdio. |
| `founder_sales.csv` | Contains 10,962 synthetic daily product and campaign records, including the three demo scenarios below. |
| `requirements.txt` | Installs the MCP 1.x SDK used by the server. |

## Run locally

Use Python 3.10 or newer and run these commands from the project folder. The standalone demo uses the Python standard library.

```bash
python demo.py 2026-11-02
python demo.py 2026-11-04
python demo.py 2026-11-06
```

| Report date | Prior-day revenue | Report-day revenue | What to look for |
| --- | ---: | ---: | --- |
| 2026-11-02 | $700 | $325 | The mug ends the day out of stock while its ad clicks stay nearly flat. |
| 2026-11-04 | $700 | $450 | Mug ad clicks drop while inventory remains available. |
| 2026-11-06 | $700 | $700 | Revenue is flat and there is no sales decline to explain. |

Each row represents one SKU and campaign on one date. Revenue is units sold multiplied by price. Ad clicks cover paid campaign traffic. Ending inventory shows the stock level at the close of the day, so it cannot establish the time of a stockout.

## Connect Hermes on Windows

Install Hermes Agent and select a model provider with `hermes model`. Then open PowerShell in the project folder and run these commands.

```powershell
py -m venv .venv
$demoPython = (Resolve-Path '.\.venv\Scripts\python.exe').Path
& $demoPython -m pip install -r requirements.txt
$demoServer = (Resolve-Path '.\server.py').Path
hermes mcp add founder_sales --command "$demoPython" --args "$demoServer"
hermes mcp test founder_sales
```

If your Python command is `python`, use `python -m venv .venv` in the first line. If `founder_sales` is already registered for this project folder, skip the add command and run the connection test.

The connection test should discover two tools. Both accept a `report_date` in YYYY-MM-DD format and compare it with the previous day.

- `compare_store` returns revenue and ending inventory by SKU.
- `compare_campaigns` returns ad clicks and spend by SKU.

The requirements file keeps the SDK on MCP 1.x because `server.py` uses the 1.x `FastMCP` import. If the connection closes, run `& $demoPython $demoServer` directly to see startup errors.

## Try the investigation

Start a fresh session with `hermes` and ask:

> Investigate why store revenue fell on 2026-11-02 compared with the previous day. Call both compare_store and compare_campaigns from founder_sales. Report the total change, the product that drove it, and one next step. Explain which observations support your hypothesis.

The expected answer is a **$375 revenue decline (53.6%)**, entirely from the mug. Mug ad clicks went from 500 to 495, and ending inventory fell from 20 to zero. The next step is to check when the mug sold out before deciding whether to change the campaign.

Python reads the CSV locally. Hermes sends the selected tool results to its configured model provider to generate the explanation.

[Hermes MCP documentation](https://hermes-agent.nousresearch.com/docs/user-guide/features/mcp)
