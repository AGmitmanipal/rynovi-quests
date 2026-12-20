"""Day 9 · The job API

A tiny jobs board API. The "database" is the JOBS dict below. The tests call your API with
FastAPI's TestClient, so you don't need to run a server (but you can: fastapi dev quests/day09/jobs_api.py).

Run `python quest.py 9` after each TODO.
"""
from fastapi import FastAPI, HTTPException, Response, status, Depends, Query  # noqa: F401
from pydantic import BaseModel, Field  # noqa: F401
from sqlmodel import Field, Session, SQLModel, create_engine, select
from typing import Optional, Annotated
from contextlib import asynccontextmanager

START = {
    1: {"title": "AI Engineer", "company": "Sarvam", "salary_lpa": 24.0},
    2: {"title": "ML Intern", "company": "Swiggy", "salary_lpa": 6.0},
    3: {"title": "Data Scientist", "company": "Zepto", "salary_lpa": None},
}
JOBS: dict[int, dict] = {}




class Job(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(min_length=2)
    company: str
    salary_lpa: Optional[float] = Field(default=None, ge=0)


class JobIn(SQLModel, BaseModel):
    title: str = Field(min_length=2)
    company: str
    salary_lpa: Optional[float] = Field(default=None, ge=0)

    # TODO 9.2 · Fields for a new job:
    #   title: str with at least 2 characters (Field(min_length=2))
    #   company: str
    #   salary_lpa: float or None, default None, can't be negative

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]

app = FastAPI(title="Rynovi jobs", dependencies=[Depends(create_db_and_tables, scope="lifespan")])

# TODO 9.1 · Two endpoints:
#   GET /jobs           -> a list of every job, each as {"id": ..., "title": ..., "company": ..., "salary_lpa": ...}
#   GET /jobs/{job_id}  -> that one job, same shape. If it doesn't exist: 404 with detail "job not found"
#                          (raise HTTPException(status_code=404, detail="job not found"))

@app.get("/jobs/{job_id}")
def get_job_with_id(session: SessionDep, job_id: int):
    try:
        job = session.get(Job, job_id)
        return job
    except KeyError:
        raise HTTPException(status_code=404, detail="job not found")
    

# TODO 9.2 · POST /jobs takes a JobIn, stores it with the next id (biggest id + 1),
#            and returns the new job (with its id) and status code 201.

@app.post("/jobs")
def create_job(session: SessionDep, new_job: JobIn, status_code=status.HTTP_201_CREATED):
    session.add(new_job)
    session.commit()
    session.refresh(hero)
    return new_job



# TODO 9.3 · Let GET /jobs take an optional query parameter min_salary (a float).
#            /jobs?min_salary=10 returns only jobs whose salary_lpa is at least 10 (jobs with no salary are left out).

@app.get("/jobs")
def get_job_with_min_salary(session: SessionDep, min_salary: float = None):
    statement = select(Job)
    if min_salary != None:
        statement = statement.where(Job.salary_lpa >= min_salary)
    return session.exec(statement).all()
    

# TODO 9.4 · DELETE /jobs/{job_id} removes the job and returns status 204 with no body.
#            Deleting a job that doesn't exist gives 404 "job not found".

@app.delete("/jobs/{job_id}")
def delete_job_with_id(session: SessionDep, job_id: int, status_code=status.HTTP_204_NO_CONTENT):
    job = session.get(Job, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Hero not found")
    session.delete(job)
    session.commit()
    
# - Swap the in-memory dict for SQLite (Day 8's SQL) so jobs survive a restart
# - Add `PATCH /jobs/{id}` to update just the salary
# - Add a `search` query parameter that matches the title or company

