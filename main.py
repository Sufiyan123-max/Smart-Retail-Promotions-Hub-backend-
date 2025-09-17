import os
from datetime import date
from typing import Optional

import qrcode
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse, FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy.orm import Session

from db import SessionLocal, engine
from models import Base, Campaign

API_KEY = os.getenv("API_KEY", "supersecretapikey")
# Set to "1" to disable API key checks in development (NOT for production)
DEV_DISABLE_AUTH = os.getenv("DEV_DISABLE_AUTH", "0") == "1"

app = FastAPI()

# Enable CORS (allow all origins for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def require_api_key(x_api_key: Optional[str] = Header(None)):
    # Debug: show whether header present (masked) and dev auth status
    try:
        client_ip = os.environ.get('REMOTE_ADDR', 'unknown')
    except Exception:
        client_ip = 'unknown'
    def mask_key(k: Optional[str]):
        if not k:
            return None
        if len(k) <= 4:
            return '*' * len(k)
        return k[:2] + '*' * (len(k) - 4) + k[-2:]

    masked = mask_key(x_api_key)
    print(f"[auth-debug] DEV_DISABLE_AUTH={DEV_DISABLE_AUTH} client_ip={client_ip} X-API-Key={masked}")

    if DEV_DISABLE_AUTH:
        return

    # Header may be missing or not match expected API_KEY
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API Key")


class CampaignCreate(BaseModel):
    name: str
    description: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    discount_type: Optional[str] = None
    discount_value: Optional[float] = None
    status: Optional[str] = "Draft"


class CampaignUpdate(BaseModel):
    name: Optional[str]
    description: Optional[str]
    start_date: Optional[date]
    end_date: Optional[date]
    discount_type: Optional[str]
    discount_value: Optional[float]
    status: Optional[str]


@app.on_event("startup")
def startup_event():
    # ensure tables exist
    Base.metadata.create_all(bind=engine)
    os.makedirs("static", exist_ok=True)
    # mount static files to serve QR codes, images, etc.
    try:
        app.mount("/static", StaticFiles(directory="static"), name="static")
    except Exception:
        # if called multiple times (reload), ignore
        pass


@app.get("/campaigns", dependencies=[Depends(require_api_key)])
def list_campaigns(db: Session = Depends(get_db)):
    return db.query(Campaign).all()


@app.get("/campaigns/{campaign_id}", dependencies=[Depends(require_api_key)])
def get_campaign(campaign_id: int, db: Session = Depends(get_db)):
    c = db.query(Campaign).filter(Campaign.campaign_id == campaign_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return c


@app.post("/campaigns", dependencies=[Depends(require_api_key)])
def create_campaign(payload: CampaignCreate, db: Session = Depends(get_db)):
    c = Campaign(
        name=payload.name,
        description=payload.description,
        start_date=payload.start_date,
        end_date=payload.end_date,
        discount_type=payload.discount_type,
        discount_value=payload.discount_value,
        status=payload.status,
    )
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@app.put("/campaigns/{campaign_id}", dependencies=[Depends(require_api_key)])
def update_campaign(campaign_id: int, payload: CampaignUpdate, db: Session = Depends(get_db)):
    c = db.query(Campaign).filter(Campaign.campaign_id == campaign_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Campaign not found")
    for field, val in payload.dict(exclude_unset=True).items():
        setattr(c, field, val)
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@app.delete("/campaigns/{campaign_id}", status_code=204, dependencies=[Depends(require_api_key)])
def delete_campaign(campaign_id: int, db: Session = Depends(get_db)):
    c = db.query(Campaign).filter(Campaign.campaign_id == campaign_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Campaign not found")
    db.delete(c)
    db.commit()
    return None


@app.post("/publishCampaign/{campaign_id}", dependencies=[Depends(require_api_key)])
def publish_campaign(campaign_id: int, db: Session = Depends(get_db)):
    c = db.query(Campaign).filter(Campaign.campaign_id == campaign_id).first()
    if not c:
        raise HTTPException(status_code=404, detail="Campaign not found")
    c.status = "Live"
    db.add(c)
    db.commit()
    db.refresh(c)

    # mock public URL
    public_url = f"https://example.com/campaigns/{c.campaign_id}"

    # generate QR code and save to static/
    qr_path = os.path.join("static", f"campaign_{c.campaign_id}_qr.png")
    img = qrcode.make(public_url)
    img.save(qr_path)

    return {"public_url": public_url, "qr_code_path": qr_path}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def root():
    # redirect to the interactive docs for convenience
    return RedirectResponse(url="/docs")


@app.get('/favicon.ico')
def favicon():
    # return 204 No Content to avoid 404 noise; replace with a real icon if available
    return Response(status_code=204)
