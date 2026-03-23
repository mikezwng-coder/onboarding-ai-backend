from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Article, User
from ..schemas import RecommendationsResponse, RecommendedArticleBrief
from ..services.recommendation_service import article_to_brief_dict, pick_recommendations

router = APIRouter()


@router.get("/users/{user_id}/recommendations", response_model=RecommendationsResponse)
def get_recommendations(user_id: int, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    articles = db.query(Article).order_by(Article.id.asc()).all()
    matched_tags, chosen = pick_recommendations(user, articles)
    all_briefs = [RecommendedArticleBrief.model_validate(article_to_brief_dict(a)) for a in articles]
    briefs = [RecommendedArticleBrief.model_validate(article_to_brief_dict(a)) for a in chosen]

    return RecommendationsResponse(
        user_id=user.id,
        role=user.role,
        matched_tags=matched_tags,
        recommendations=briefs,
        all_articles=all_briefs,
    )
