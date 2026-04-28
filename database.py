from sqlalchemy import create_engine, Column, Integer, Float, String
from sqlalchemy.orm import declarative_base, sessionmaker
import pandas as pd
import nh3

Base = declarative_base()
engine = create_engine("sqlite:///igs_data.db")

class CensusTract(Base):
    __tablename__ = "census_tracts"

    id = Column(Integer, primary_key=True)
    census_tract = Column(String, unique=True)
    inclusion_score = Column(Float)
    growth_score = Column(Float)
    economy_score = Column(Float)
    community_score = Column(Float)

Base.metadata.create_all(engine)

SessionLocal = sessionmaker(bind=engine)

def init_db():
    df = pd.read_csv("igs_data.csv")

    with SessionLocal() as session:
        existing_tracts = {
            row.census_tract
            for row in session.query(CensusTract.census_tract).all()
        }

        for _, row in df.iterrows():
            clean_tract = nh3.clean(str(row["census_tract"]))

            if clean_tract not in existing_tracts:
                tract = CensusTract(
                    census_tract=clean_tract,
                    inclusion_score=row["inclusion_score"],
                    growth_score=row["growth_score"],
                    economy_score=row["economy_score"],
                    community_score=row["community_score"],
                )
                session.add(tract)

        session.commit()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

init_db()