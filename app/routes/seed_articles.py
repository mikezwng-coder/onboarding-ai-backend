from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import SeedArticlesResponse
from ..seed_data import seed_articles_if_empty

router = APIRouter()


@router.post("/seed-articles", response_model=SeedArticlesResponse)
def seed_articles_endpoint(db: Session = Depends(get_db)):
    inserted, total = seed_articles_if_empty(db)
    return SeedArticlesResponse(inserted=inserted, total=total)
