from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Article
from ..schemas import ArticleResponse, RecommendedArticleBrief
from ..services.recommendation_service import article_to_brief_dict

router = APIRouter()


@router.get("/articles", response_model=list[RecommendedArticleBrief])
def list_articles(db: Session = Depends(get_db)):
    rows = db.query(Article).order_by(Article.id.asc()).all()
    return [RecommendedArticleBrief.model_validate(article_to_brief_dict(a)) for a in rows]


@router.get("/articles/{article_id}", response_model=ArticleResponse)
def get_article(article_id: int, db: Session = Depends(get_db)):
    article = db.get(Article, article_id)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article
