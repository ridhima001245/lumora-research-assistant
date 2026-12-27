from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Project, Paper, PaperSection, PaperChunk
from app.schemas.project import ProjectCreate, ProjectResponse
from app.services.pdf_parser import chunk_text

router = APIRouter(prefix="/projects", tags=["Projects"])

@router.get("", response_model=List[ProjectResponse])
def list_projects(db: Session = Depends(get_db)):
    projects = db.query(Project).all()
    res = []
    for p in projects:
        count = db.query(Paper).filter(Paper.project_id == p.id).count()
        p_res = ProjectResponse.from_orm(p)
        p_res.paper_count = count
        res.append(p_res)
    return res

@router.post("", response_model=ProjectResponse)
def create_project(data: ProjectCreate, db: Session = Depends(get_db)):
    proj = Project(name=data.name, description=data.description)
    db.add(proj)
    db.commit()
    db.refresh(proj)
    p_res = ProjectResponse.from_orm(proj)
    p_res.paper_count = 0
    return p_res

@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    count = db.query(Paper).filter(Paper.project_id == proj.id).count()
    p_res = ProjectResponse.from_orm(proj)
    p_res.paper_count = count
    return p_res

@router.delete("/{project_id}")
def delete_project(project_id: int, db: Session = Depends(get_db)):
    proj = db.query(Project).filter(Project.id == project_id).first()
    if not proj:
        raise HTTPException(status_code=404, detail="Project not found")
    db.delete(proj)
    db.commit()
    return {"message": "Project deleted successfully"}

@router.post("/seed-sample")
def seed_sample_project(db: Session = Depends(get_db)):
    """
    Seeds a sample project populated with the benchmark papers from Table 1 of the LUMORA synopsis:
    Agarwal et al. (2024), Schmidgall et al. (2025), Ali et al. (2024), Scherbakov et al. (2025), Hou et al. (2024).
    """
    existing = db.query(Project).filter(Project.name == "LUMORA Benchmark Literature Corpus").first()
    if existing:
        paper_count = db.query(Paper).filter(Paper.project_id == existing.id).count()
        return {
            "message": "Sample project already exists",
            "project_id": existing.id,
            "paper_count": paper_count
        }

    proj = Project(
        name="LUMORA Benchmark Literature Corpus",
        description="Curated corpus of scholarly papers on LLM-based literature review, RAG, and automated gap identification."
    )
    db.add(proj)
    db.commit()
    db.refresh(proj)

    sample_papers = [
        {
            "title": "Cross-domain Automated Literature Review Using Retrieval-Augmented Generation",
            "authors": "Agarwal, S., Sharma, R., Gupta, V.",
            "year": 2024,
            "doi": "pmc.ncbi.nlm.nih/articles/PMC10294821",
            "abstract": "We present an automated literature review framework leveraging GPT models with keyword extraction and re-ranking. The pipeline demonstrates high precision across multidisciplinary corpora but suffers from retrieval dependency and hallucination risks when queries cross specialized niche domains.",
            "sections": {
                "methodology": "Two-step retrieval with dense bi-encoder re-ranking. Extracted candidate abstracts are summarized using prompt-engineered GPT models.",
                "dataset": "3,400 open-access PMC articles across medicine, life sciences, and bio-engineering.",
                "results": "Achieved 0.81 precision in relevant paper identification, outperforming BM25 keyword baselines.",
                "limitations": "Retrieval dependency remains high. If relevant papers use atypical nomenclature, recall drops significantly, causing hallucinated syntheses.",
                "future_work": "Integration of domain ontology graphs and multi-document constraint reasoning."
            }
        },
        {
            "title": "Agentic Workflows for End-to-End Scientific Research Assistance",
            "authors": "Schmidgall, S., Harris, C., Ramesh, P.",
            "year": 2025,
            "doi": "arxiv:2501.08492",
            "abstract": "This paper explores multi-agent LLM systems orchestrating literature search, hypothesis generation, and experimental design. While end-to-end automation accelerates initial discovery, quality rapidly declines without rigorous human-in-the-loop oversight.",
            "sections": {
                "methodology": "Autonomous multi-agent LangGraph system with designated reviewer and synthesizer agents evaluating draft hypotheses.",
                "dataset": "500 peer-reviewed computer science and artificial intelligence preprints from arXiv.",
                "results": "Reduces survey drafting time by 65%, but hallucination rate in citation key matching was 12%.",
                "limitations": "High computational cost and API latency. Multi-agent coordination errors occasionally lead to cyclical loops and unsupported conclusions.",
                "future_work": "Incorporation of deterministic vector index verification and explainable fact-checking submodules."
            }
        },
        {
            "title": "Automated Literature Review Generation via SciTLDR and Multi-Document RAG",
            "authors": "Ali, M., Hussain, K., Roberts, T.",
            "year": 2024,
            "doi": "arxiv:2408.11203",
            "abstract": "We evaluate GPT-3.5-turbo, T5, and spaCy for multi-paper comparative synthesis. While ROUGE metrics indicate strong textual overlap, existing evaluation metrics completely lack factuality verification, obscuring subtle hallucinations in generated literature surveys.",
            "sections": {
                "methodology": "Pipeline coupling SciTLDR extreme summarization with RAG retrieval over dense vector stores using FAISS.",
                "dataset": "SciTLDR and arXiv computer science literature corpus consisting of 1,200 papers.",
                "results": "ROUGE-L score of 44.2 achieved on automated literature review benchmarks.",
                "limitations": "Standard ROUGE scores fail to capture semantic contradictions or truthfulness. LLM periodically synthesizes conflicting findings as harmonious.",
                "future_work": "Developing an Explainable AI (XAI) metric that validates cross-paper claim alignment against quoted source text."
            }
        },
        {
            "title": "Human-LLM Consensus Screening for Systematic and Scoping Reviews",
            "authors": "Scherbakov, A., Petrov, D., Lindqvist, E.",
            "year": 2025,
            "doi": "arxiv:2502.04381",
            "abstract": "We analyze GPT-4o and Scite.ai across systematic literature reviews. While the system effectively filters irrelevant titles, numeric data extraction and sensitivity to prompt formulation remain persistent challenges for quantitative meta-analyses.",
            "sections": {
                "methodology": "Dual-stage human-LLM consensus protocol using few-shot prompt templates and citation sentiment indexing.",
                "dataset": "180 systematic reviews from Cochrane and IEEE transactions.",
                "results": "Agreement with human expert screeners reached kappa=0.78 for title/abstract screening.",
                "limitations": "Weak extraction of numeric parameters, sample sizes, and p-values. High sensitivity to slight variations in prompt wording.",
                "future_work": "Structured table parsing with specialized vision-language models and deterministic schema validators."
            }
        },
        {
            "title": "Large Language Models in Software Engineering: A 395-Paper Systematic Literature Review",
            "authors": "Hou, X., Zhao, Y., Wang, T., Zhang, L.",
            "year": 2024,
            "doi": "academic.oup/softeng/2024/09",
            "abstract": "We conduct a comprehensive systematic review of 395 publications utilizing LLMs in software engineering. We identify critical gaps in benchmark contamination, industrial applicability, and lack of reproducible evaluation frameworks.",
            "sections": {
                "methodology": "Rigorous PRISMA-compliant systematic literature review methodology with multi-reviewer cross-validation.",
                "dataset": "395 peer-reviewed papers published between 2020 and 2024 across ICSE, FSE, and ASE.",
                "results": "Comprehensive taxonomy of LLM4SE tasks, highlighting that 82% of studies focus on code generation while literature synthesis remains largely unexplored.",
                "limitations": "Confined to software engineering domain. Empirical research gaps identified in literature are reported narratively without automated extraction tools.",
                "future_work": "Cross-domain automated gap discovery tools that infer implicit limitations across disparate scientific fields."
            }
        }
    ]

    for p_info in sample_papers:
        paper = Paper(
            project_id=proj.id,
            title=p_info["title"],
            authors=p_info["authors"],
            publication_year=p_info["year"],
            doi=p_info["doi"],
            abstract=p_info["abstract"],
            file_name=f"{p_info['doi'].replace('/', '_')}.pdf",
            file_size_kb=245.5,
            status="processed",
            full_text=p_info["abstract"] + "\n\n" + "\n\n".join(f"{k.upper()}:\n{v}" for k, v in p_info["sections"].items())
        )
        db.add(paper)
        db.commit()
        db.refresh(paper)

        # Add section rows
        for s_type, s_content in p_info["sections"].items():
            sec = PaperSection(
                paper_id=paper.id,
                section_type=s_type,
                title=s_type.replace("_", " ").title(),
                content=s_content
            )
            db.add(sec)

        # Add chunks for vector store
        chunks = chunk_text(paper.full_text, chunk_size=300, overlap=50)
        for idx, c_text in enumerate(chunks):
            chunk = PaperChunk(
                paper_id=paper.id,
                chunk_index=idx,
                section_type="general",
                content=c_text
            )
            db.add(chunk)
        db.commit()

    return {"message": "Successfully seeded LUMORA benchmark literature corpus!", "project_id": proj.id, "paper_count": len(sample_papers)}
