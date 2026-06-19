from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from pdf_reports import generate_sacs_pdf, generate_tcc_pdf
from sample_data import seed_sample_client

app = FastAPI(title="AW Client Report Portal")


FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
clients: dict[str, dict] = {}


def _to_dict(model: BaseModel) -> dict:
    if hasattr(model, "model_dump"):
        return model.model_dump()
    return model.dict()


@app.on_event("startup")
def load_sample_data():
    seed_sample_client(clients)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ClientProfile(BaseModel):
    id: str
    name: str
    spouse_name: Optional[str] = ""
    dob: Optional[str] = ""
    age: Optional[int] = None
    ssn_last4: Optional[str] = ""
    monthly_salary: float = 0
    expense_budget: float = 0
    has_retirement: bool = True
    has_non_retirement: bool = True
    has_joint: bool = False
    has_trust: bool = False


class QuarterlyBalances(BaseModel):
    spouse1_ira: float = 0
    spouse1_roth: float = 0
    spouse2_ira: float = 0
    spouse2_roth: float = 0
    brokerage: float = 0
    joint_account: float = 0
    trust_balance: float = 0
    home_value: float = 0
    mortgage: float = 0
    other_liabilities: float = 0
    other_inflow: float = 0
    other_outflow: float = 0


class ClientRecord(BaseModel):
    profile: ClientProfile
    balances: QuarterlyBalances = QuarterlyBalances()


def calculate(client: ClientRecord) -> dict:
    p, b = client.profile, client.balances

    inflow = p.monthly_salary + b.other_inflow
    outflow = p.expense_budget + b.other_outflow
    excess = inflow - outflow

    spouse1_retirement = b.spouse1_ira + b.spouse1_roth
    spouse2_retirement = b.spouse2_ira + b.spouse2_roth
    retirement_total = spouse1_retirement + spouse2_retirement

    non_retirement_total = b.brokerage + b.joint_account
    trust_total = b.trust_balance if p.has_trust else 0
    liabilities_total = b.mortgage + b.other_liabilities

    assets_total = retirement_total + non_retirement_total + trust_total + b.home_value
    net_worth = assets_total - liabilities_total

    return {
        "inflow": inflow,
        "outflow": outflow,
        "excess": excess,
        "spouse1_retirement": spouse1_retirement,
        "spouse2_retirement": spouse2_retirement,
        "retirement_total": retirement_total,
        "non_retirement_total": non_retirement_total,
        "trust_total": trust_total,
        "home_value": b.home_value,
        "liabilities_total": liabilities_total,
        "assets_total": assets_total,
        "net_worth": net_worth,
    }


def _get_client(client_id: str) -> ClientRecord:
    raw = clients.get(client_id)
    if not raw:
        raise HTTPException(status_code=404, detail="Client not found")
    return ClientRecord(**raw)


@app.get("/")
def root():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/clients")
def list_clients():
    return [
        {"id": cid, "name": data["profile"]["name"]}
        for cid, data in clients.items()
    ]


@app.post("/client")
def save_client(record: ClientRecord):
    clients[record.profile.id] = _to_dict(record)
    return {"message": "Client saved", "calculations": calculate(record)}


@app.get("/client/{client_id}")
def get_client(client_id: str):
    record = _get_client(client_id)
    return {"profile": record.profile, "balances": record.balances, "calculations": calculate(record)}


@app.get("/client/{client_id}/calculate")
def get_calculations(client_id: str):
    return calculate(_get_client(client_id))


@app.get("/report/{client_id}/{report_type}")
def generate_report(client_id: str, report_type: str):
    record = _get_client(client_id)
    calc = calculate(record)
    name = record.profile.name

    if report_type == "sacs":
        filename = generate_sacs_pdf(name, calc)
    elif report_type == "tcc":
        filename = generate_tcc_pdf(name, calc)
    elif report_type == "both":
        sacs = generate_sacs_pdf(name, calc)
        tcc = generate_tcc_pdf(name, calc)
        return {
            "message": "Reports generated",
            "files": {"sacs": sacs, "tcc": tcc},
            "calculations": calc,
        }
    else:
        raise HTTPException(status_code=400, detail="Report type must be sacs, tcc, or both")

    return {"message": "Report generated", "file": filename, "calculations": calc}


@app.get("/download/{filename}")
def download_report(filename: str):
    from pdf_reports import REPORTS_DIR

    safe_name = Path(filename).name
    path = REPORTS_DIR / safe_name
    if not path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path, media_type="application/pdf", filename=safe_name)


app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")
