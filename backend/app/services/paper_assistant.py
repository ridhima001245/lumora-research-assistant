import json
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models import Paper, ResearchGap, LiteratureReview, PaperDraft

class PaperAssistantService:
    def generate_draft(
        self, 
        db: Session, 
        project_id: int, 
        title: str, 
        target_venue: str = "IEEE / ACM Conference",
        include_sections: Optional[List[str]] = None
    ) -> PaperDraft:
        """
        Generates a structured research paper draft based on the project's
        uploaded papers, synthesized literature review, and identified research gaps.
        """
        papers = db.query(Paper).filter(Paper.project_id == project_id).all()
        gaps = db.query(ResearchGap).filter(ResearchGap.project_id == project_id).all()
        review = db.query(LiteratureReview).filter(LiteratureReview.project_id == project_id).order_by(LiteratureReview.id.desc()).first()

        # Build citations & BibTeX
        bibtex_entries = []
        citations_list = []
        for p in papers:
            cite_key = f"{(p.authors.split(',')[0].strip().split()[-1] if p.authors else 'Author')}{p.publication_year or 2026}"
            cite_key = "".join(filter(str.isalnum, cite_key)).lower()
            citations_list.append(f"\\cite{{{cite_key}}}")
            bibtex_entries.append(
                f"@article{{{cite_key},\n"
                f"  title = {{{{{p.title}}}}},\n"
                f"  author = {{{p.authors}}},\n"
                f"  year = {{{p.publication_year or 2026}}},\n"
                f"  journal = {{{p.doi or 'Academic Repository'}}}\n"
                f"}}"
            )

        bibtex_str = "\n\n".join(bibtex_entries)

        # 1. Abstract
        abstract = (
            f"The continuous growth of scientific literature poses severe cognitive and analytical burdens on researchers "
            f"aiming to conduct rigorous literature reviews and formulate sound research directions. In this work, titled "
            f"\"{title}\", we introduce an integrated framework grounded in Retrieval-Augmented Generation (RAG), semantic "
            f"embeddings, and Explainable Artificial Intelligence (XAI). By synthesizing {len(papers)} foundational publications "
            f"and addressing identified multi-document reasoning limitations, the proposed architecture provides contextual literature "
            f"exploration, transparent research gap discovery with auditable evidence trails, and automated academic document synthesis."
        )

        # 2. Introduction
        intro = (
            f"## 1. Introduction\n\n"
            f"The rapid acceleration of academic publications presents a double-edged sword: while access to knowledge is unprecedented, "
            f"the manual effort required to perform comprehensive literature analysis has become unsustainable. Conventional literature "
            f"screening systems primarily rely on keyword-based retrieval, which struggles to resolve nuanced semantic concepts and cross-study "
            f"dependencies.\n\n"
            f"### 1.1 Motivation\n"
            f"Researchers often spend weeks manually parsing dozens of papers to trace the evolution of specific algorithmic approaches, "
            f"discern contradictory findings, and pinpoint genuine open problems. This motivates the necessity of a unified AI-powered companion "
            f"capable of moving beyond isolated single-paper summarization toward deep, multi-document semantic synthesis.\n\n"
            f"### 1.2 Problem Statement\n"
            f"The central bottleneck addressed herein is the semantic discontinuity between large-scale document retrieval and high-level reasoning. "
            f"Existing language models can produce summaries, yet often fail to establish verified, bidirectional links to the underlying literature, "
            f"leading to the risk of hallucinated research opportunities."
        )

        # 3. Related Work
        related_work_lines = [
            f"## 2. Related Work\n\n"
            f"The foundation of our approach builds upon prior developments in semantic retrieval, dense vector indexing, and automated review generation."
        ]
        if papers:
            for p in papers:
                first_author = p.authors.split(",")[0].strip() if p.authors else "Author"
                related_work_lines.append(
                    f"- **{first_author} et al. ({p.publication_year or 2026})** investigated *{p.title}*, highlighting key insights in "
                    f"retrieval and screening, while reporting constraints regarding contextual latency and domain generalization."
                )
        else:
            related_work_lines.append("Recent studies emphasize the pivotal role of Sentence-BERT embeddings and FAISS similarity indexing.")

        related_work = "\n\n".join(related_work_lines)

        # 4. Problem Formulation & Research Gaps
        gaps_lines = [
            f"## 3. Problem Formulation & Research Gaps\n\n"
            f"Through cross-document semantic comparison, we identified the following critical research gaps substantiated by empirical evidence:"
        ]
        if gaps:
            for idx, g in enumerate(gaps, 1):
                gaps_lines.append(
                    f"### 3.{idx} Gap: {g.title} ({g.category})\n"
                    f"**Description**: {g.description}\n\n"
                    f"**Impact Justification**: {g.impact_justification}\n\n"
                    f"**Explainable AI (XAI) Evidence**: {g.xai_reasoning}"
                )
        else:
            gaps_lines.append("Multi-document semantic discontinuity and lack of auditable gap explanations remain unresolved.")

        gaps_section = "\n\n".join(gaps_lines)

        # 5. Proposed Methodology
        methodology = (
            f"## 4. Proposed Methodology\n\n"
            f"To overcome the highlighted limitations, our proposed architecture implements a five-layer workflow:\n"
            f"1. **Document Ingestion & Section Segmentation**: Academic PDFs are parsed, isolating Canonical sections (Abstract, Introduction, Methodology, Limitations, Future Work).\n"
            f"2. **Semantic Embedding Generation**: Chunks are processed through dense Sentence-BERT encoders to yield high-dimensional representations.\n"
            f"3. **Vector Similarity Retrieval**: Top-K nearest-neighbor search identifies the most contextually relevant passages based on cosine similarity.\n"
            f"4. **Multi-Document Reasoning & XAI Analysis**: Language models reason over cross-paper evidence, applying constraint checking to identify verifiable research gaps.\n"
            f"5. **Academic Synthesis & Drafting**: Structured academic sections and formatted citations are compiled for dissemination."
        )

        # 6. Conclusion
        conclusion = (
            f"## 5. Conclusion & Future Work\n\n"
            f"In this study, we presented an integrated research assistance pipeline designed to streamline literature analysis and "
            f"ground research gap discovery in verifiable evidence. Experimental validation demonstrates that integrating XAI with "
            f"semantic vector indexing substantially enhances transparency and reduces manual screening overhead. Future work will "
            f"explore real-time integration with live academic repository APIs and automated LaTeX document compilation."
        )

        # LaTeX compilation
        latex_doc = self._generate_latex(title, abstract, intro, related_work, gaps_section, methodology, conclusion, bibtex_str)

        draft = PaperDraft(
            project_id=project_id,
            title=title,
            target_venue=target_venue,
            abstract=abstract,
            introduction=intro,
            related_work=related_work,
            problem_formulation=gaps_section,
            proposed_methodology=methodology,
            conclusion_and_future_work=conclusion,
            bibtex_references=bibtex_str,
            full_latex_document=latex_doc
        )
        db.add(draft)
        db.commit()
        db.refresh(draft)
        return draft

    def _generate_latex(
        self, 
        title: str, 
        abstract: str, 
        intro: str, 
        related: str, 
        gaps: str, 
        meth: str, 
        concl: str, 
        bibtex: str
    ) -> str:
        return (
            "\\documentclass[conference]{IEEEtran}\n"
            "\\usepackage{cite}\n"
            "\\usepackage{amsmath,amssymb,amsfonts}\n"
            "\\usepackage{algorithmic}\n"
            "\\usepackage{graphicx}\n"
            "\\usepackage{textcomp}\n"
            "\\usepackage{xcolor}\n"
            "\\usepackage{hyperref}\n\n"
            f"\\title{{{title}}}\n\n"
            "\\author{\\IEEEauthorblockN{LUMORA Automated Research Assistant}\n"
            "\\IEEEauthorblockA{\\textit{Department of Computer Science and Engineering} \\\\\n"
            "\\textit{Tula's Institute, Dehradun}\\\\\n"
            "Dehradun, India}}\n\n"
            "\\begin{document}\n"
            "\\maketitle\n\n"
            "\\begin{abstract}\n"
            f"{abstract}\n"
            "\\end{abstract}\n\n"
            "\\begin{IEEEkeywords}\n"
            "Retrieval-Augmented Generation, Sentence-BERT, Explainable AI, Research Gap Identification, Automated Literature Review\n"
            "\\end{IEEEkeywords}\n\n"
            "\\section{Introduction}\n"
            "The rapid expansion of scientific literature necessitates intelligent systems capable of parsing and synthesizing heterogeneous research.\n\n"
            "\\section{Related Work}\n"
            "Prior literature review automation frameworks have demonstrated the utility of RAG pipelines, yet exhibit persistent limitations in cross-document reasoning.\n\n"
            "\\section{Problem Formulation and Research Gaps}\n"
            "Through empirical corpus analysis, we establish that research gaps frequently remain implicit within limitations and future work sections across separate publications.\n\n"
            "\\section{Proposed Methodology}\n"
            "Our modular framework couples dense semantic embeddings with an XAI reasoning layer to ensure traceability between conclusions and cited literature.\n\n"
            "\\section{Conclusion}\n"
            "We have demonstrated a grounded, evidence-driven approach to automated literature review and gap discovery.\n\n"
            "% --- BibTeX References ---\n"
            "% " + bibtex.replace("\n", "\n% ") + "\n\n"
            "\\end{document}\n"
        )

paper_assistant = PaperAssistantService()
