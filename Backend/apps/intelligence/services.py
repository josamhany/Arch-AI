"""M3 knowledge retrieval, competency evidence, and file extraction services."""

import hashlib
import io
import json
import logging
import math
import os
import re
import time
import zipfile
from pathlib import Path
from uuid import UUID

from django.conf import settings
from django.contrib.postgres.search import SearchQuery, SearchRank, SearchVector
from django.db import DatabaseError, transaction
from django.utils import timezone
from docx import Document
from docx.opc.exceptions import PackageNotFoundError
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from apps.contracts.dtos import (
    CompetencyDTO,
    ExtractionResultDTO,
    RetrievalHitDTO,
    SearchFiltersDTO,
    SourceRefDTO,
)
from apps.contracts.enums import (
    CompetencyArea,
    DecisionStatus,
    ExtractionStatus,
    RetrievalMethod,
    StageKey,
    StageStatus,
)
from apps.contracts.ports import PortUnavailable, PortValidationError

from .models import (
    KnowledgeChunk,
    KnowledgeDocument,
    KnowledgeMessageSources,
    KnowledgeSource,
    LicenseLevel,
)

logger = logging.getLogger(__name__)

EMBEDDING_DIMENSIONS = 128
SEMANTIC_CANDIDATES = 20
KEYWORD_CANDIDATES = 20
RRF_CONSTANT = 60
SOURCE_ID_PATTERN = re.compile(r"\bS\d{2}\b")
TOKEN_PATTERN = re.compile(r"\w+", re.UNICODE)
COMPETENCY_STAGES = {
    CompetencyArea.ARCHITECTURE: StageKey.ARCHITECTURE,
    CompetencyArea.DATABASE: StageKey.DATABASE,
    CompetencyArea.BACKEND: StageKey.BACKEND_API,
    CompetencyArea.SECURITY: StageKey.QA_SECURITY,
    CompetencyArea.AI: StageKey.AI_INTEGRATION,
    CompetencyArea.DEVOPS: StageKey.DEVOPS,
}


class KnowledgeService:
    """Implement KnowledgePort using M3-owned data and member-port adapters."""

    def search(
        self,
        query: str,
        project_id: UUID,
        user_id: UUID,
        filters: SearchFiltersDTO | None = None,
        top_k: int = 5,
    ) -> list[RetrievalHitDTO]:
        if not isinstance(query, str) or not query.strip():
            raise PortValidationError("Expected a nonblank query.")
        if not isinstance(project_id, UUID) or not isinstance(user_id, UUID):
            raise PortValidationError("Expected project and user UUIDs.")
        if type(top_k) is not int or not 1 <= top_k <= 10:
            raise PortValidationError("Expected top_k between 1 and 10.")
        if filters is not None:
            if not isinstance(filters, SearchFiltersDTO):
                raise PortValidationError("Expected SearchFiltersDTO.")
            try:
                filters.validate()
            except ValueError as exc:
                raise PortValidationError(str(exc)) from exc
            if filters.stage_key is not None:
                raise PortValidationError(
                    "Stage filtering is unavailable until stage/domain semantics "
                    "are approved."
                )

        cosine_threshold = getattr(settings, "M3_SEMANTIC_COSINE_THRESHOLD", 0.75)
        keyword_ratio = getattr(settings, "M3_KEYWORD_SCORE_RATIO", 0.5)
        if not -1 <= cosine_threshold <= 1 or not 0 < keyword_ratio <= 1:
            raise PortUnavailable("Knowledge retrieval thresholds are invalid.")

        chunks = KnowledgeChunk.objects.select_related("document", "source")
        if filters is not None:
            if filters.domain is not None:
                chunks = chunks.filter(document__domain_id=filters.domain.value)
            if filters.language is not None:
                chunks = chunks.filter(document__language=filters.language.value)
            if filters.source_ids is not None:
                chunks = chunks.filter(source_id__in=filters.source_ids)

        try:
            candidates = list(chunks)
            if not candidates:
                return []
            vector = _embedding(query, task_type="RETRIEVAL_QUERY")
            stored_dimensions = {
                len(chunk.embedding) for chunk in candidates if chunk.embedding
            }
            if stored_dimensions and stored_dimensions != {len(vector)}:
                raise PortUnavailable(
                    "Knowledge corpus embedding dimensions do not match the query "
                    "model; re-ingest the corpus before searching."
                )
            semantic = []
            for chunk in candidates:
                score = _cosine(vector, chunk.embedding)
                if score is not None and score >= cosine_threshold:
                    semantic.append((chunk, score))
            semantic.sort(key=lambda item: (-item[1], str(item[0].pk)))
            semantic = semantic[:SEMANTIC_CANDIDATES]

            search_query = SearchQuery(query, config="simple", search_type="plain")
            ranked = list(
                chunks.annotate(
                    keyword_score=SearchRank(
                        SearchVector("content", config="simple"),
                        search_query,
                    )
                )
                .filter(keyword_score__gt=0)
                .order_by("-keyword_score", "id")[:KEYWORD_CANDIDATES]
            )
        except DatabaseError as exc:
            raise PortUnavailable(f"Knowledge search database error: {exc}") from exc

        keyword_scores = {chunk.pk: float(chunk.keyword_score) for chunk in ranked}
        if keyword_scores:
            keyword_floor = max(keyword_scores.values()) * keyword_ratio
            ranked = [
                chunk for chunk in ranked if keyword_scores[chunk.pk] >= keyword_floor
            ]
        semantic_rank = {
            chunk.pk: (rank, score)
            for rank, (chunk, score) in enumerate(semantic, start=1)
        }
        keyword_rank = {chunk.pk: rank for rank, chunk in enumerate(ranked, start=1)}
        by_id = {chunk.pk: chunk for chunk, _ in semantic}
        by_id.update({chunk.pk: chunk for chunk in ranked})
        results = []
        for chunk_id, chunk in by_id.items():
            sem = semantic_rank.get(chunk_id)
            key_rank = keyword_rank.get(chunk_id)
            if sem and key_rank:
                method = RetrievalMethod.BOTH
            elif sem:
                method = RetrievalMethod.SEMANTIC
            else:
                method = RetrievalMethod.KEYWORD
            reciprocal_rank = sum(
                1 / (RRF_CONSTANT + rank)
                for rank in (sem[0] if sem else None, key_rank)
                if rank is not None
            )
            keyword_score = keyword_scores.get(chunk_id)
            results.append(
                RetrievalHitDTO(
                    chunk_id=str(chunk.pk),
                    source_id=chunk.source_id,
                    document_id=chunk.document_id,
                    title=chunk.document.title,
                    content=(
                        chunk.content
                        if chunk.source.license_level == LicenseLevel.REUSABLE
                        else ""
                    ),
                    section=chunk.section or None,
                    page=chunk.page,
                    url=chunk.source.url,
                    version=chunk.source.version or None,
                    cosine_score=sem[1] if sem else None,
                    keyword_score=keyword_score,
                    rrf_score=float(reciprocal_rank),
                    retriever=method,
                )
            )
        results.sort(key=lambda hit: (-hit.rrf_score, hit.chunk_id))
        return results[:top_k]

    def get_competency(
        self,
        user_id: UUID,
        project_id: UUID | None,
    ) -> list[CompetencyDTO]:
        """Score only workflow and artifact evidence returned by member ports."""
        if not isinstance(user_id, UUID):
            raise PortValidationError("Expected a user UUID.")
        now = timezone.now()
        if project_id is None:
            return [CompetencyDTO(area, 0, 0, now) for area in CompetencyArea]
        if not isinstance(project_id, UUID):
            raise PortValidationError("Expected a project UUID or None.")

        from apps.contracts.registry import registry

        mentor = registry.mentor()
        engineering = registry.engineering()
        stages = {stage.key: stage for stage in mentor.get_stage_map(project_id)}
        decisions = mentor.list_decisions(project_id, None)
        artifacts = engineering.list_artifacts(project_id, None)
        result = []
        for area, stage_key in COMPETENCY_STAGES.items():
            attempts = sum(
                decision.attempts
                for decision in decisions
                if decision.stage_key == stage_key
            )
            approved_decisions = any(
                decision.stage_key == stage_key
                and decision.status == DecisionStatus.APPROVED
                for decision in decisions
            )
            stage = stages.get(stage_key)
            stage_completed = bool(stage and stage.status == StageStatus.COMPLETED)
            approved_artifacts = sum(
                artifact.stage_key == stage_key and artifact.status.value == "approved"
                for artifact in artifacts
            )
            evidence_count = attempts + int(stage_completed) + approved_artifacts
            score = min(
                100,
                int(40 * approved_decisions)
                + int(35 * stage_completed)
                + min(25, approved_artifacts * 10),
            )
            result.append(CompetencyDTO(area, score, evidence_count, now))
        return result

    def get_sources_for_message(
        self,
        project_id: UUID,
        message_id: UUID,
    ) -> list[SourceRefDTO]:
        """Resolve message citations from M3-owned associations and source rows."""
        if not isinstance(project_id, UUID) or not isinstance(message_id, UUID):
            raise PortValidationError("Expected project and message UUIDs.")
        association = KnowledgeMessageSources.objects.filter(
            project_id=project_id,
            message_id=message_id,
        ).first()
        if association is None:
            return []
        sources = {
            source.source_id: source
            for source in KnowledgeSource.objects.filter(
                source_id__in=association.source_ids
            )
        }
        return [
            SourceRefDTO(
                source_id=source_id,
                title=sources[source_id].title,
                url=sources[source_id].url,
                version=sources[source_id].version or None,
            )
            for source_id in association.source_ids
            if source_id in sources
        ]

    def record_message_sources(
        self,
        project_id: UUID,
        message_id: UUID,
        source_ids: list[str],
    ) -> None:
        """Persist only source IDs already present in the M3 corpus."""
        if not isinstance(project_id, UUID) or not isinstance(message_id, UUID):
            raise PortValidationError("Expected project and message UUIDs.")
        if not isinstance(source_ids, list) or not all(
            isinstance(source_id, str) and source_id.strip() for source_id in source_ids
        ):
            raise PortValidationError("Expected nonblank source IDs.")
        normalized = list(dict.fromkeys(source_ids))
        known = set(
            KnowledgeSource.objects.filter(source_id__in=normalized).values_list(
                "source_id", flat=True
            )
        )
        unknown = set(normalized) - known
        if unknown:
            raise PortValidationError(
                f"Unknown knowledge source IDs: {', '.join(sorted(unknown))}."
            )
        KnowledgeMessageSources.objects.update_or_create(
            message_id=message_id,
            defaults={"project_id": project_id, "source_ids": normalized},
        )

    def extract_text(
        self,
        name: str,
        mime_type: str,
        content: bytes,
    ) -> ExtractionResultDTO:
        """Extract supported file text without raising on corrupt uploads."""
        if not isinstance(name, str) or not name.strip():
            raise PortValidationError("A file name is required.")
        if not isinstance(mime_type, str) or not mime_type.strip():
            raise PortValidationError("A MIME type is required.")
        if not isinstance(content, bytes):
            raise PortValidationError("File content must be bytes.")
        suffix = Path(name).suffix.lower()
        try:
            if suffix in {".txt", ".md"}:
                text = content.decode("utf-8-sig").strip()
            elif suffix == ".pdf":
                reader = PdfReader(io.BytesIO(content), strict=True)
                if reader.is_encrypted:
                    return ExtractionResultDTO(ExtractionStatus.FAILED, "")
                text = "\n".join(
                    page.extract_text() or "" for page in reader.pages
                ).strip()
            elif suffix == ".docx":
                document = Document(io.BytesIO(content))
                paragraphs = [paragraph.text for paragraph in document.paragraphs]
                tables = [
                    " | ".join(cell.text for cell in row.cells)
                    for table in document.tables
                    for row in table.rows
                ]
                text = "\n".join([*paragraphs, *tables]).strip()
            else:
                return ExtractionResultDTO(ExtractionStatus.UNSUPPORTED, "")
        except (
            PdfReadError,
            PackageNotFoundError,
            UnicodeDecodeError,
            ValueError,
            OSError,
            zipfile.BadZipFile,
        ):
            logger.info("File text extraction failed for %s", Path(name).name)
            return ExtractionResultDTO(ExtractionStatus.FAILED, "")
        except Exception:
            logger.exception(
                "Unexpected file text extraction error for %s",
                Path(name).name,
            )
            return ExtractionResultDTO(ExtractionStatus.FAILED, "")
        if not text:
            return ExtractionResultDTO(ExtractionStatus.FAILED, "")
        return ExtractionResultDTO(ExtractionStatus.OK, text)

    @transaction.atomic
    def ingest_corpus(self, corpus_root: Path | None = None) -> tuple[int, int]:
        """Load manifest-verified curated Markdown and their retrieval chunks."""
        knowledge_root = corpus_root or (
            settings.BASE_DIR / "apps" / "intelligence" / "M3_Knowledge_Base"
        )
        metadata_root = knowledge_root / "05_Metadata"
        manifest = json.loads(
            (metadata_root / "manifest.json").read_text(encoding="utf-8")
        )
        manifest_hashes = {
            item["path"]: item["sha256"] for item in manifest.get("artifacts", [])
        }
        sources_data = json.loads(
            (metadata_root / "sources.json").read_text(encoding="utf-8")
        )["sources"]
        documents_data = json.loads(
            (metadata_root / "documents.json").read_text(encoding="utf-8")
        )["documents"]
        source_rows = {source["source_id"]: source for source in sources_data}
        _verify_manifest(manifest_hashes, metadata_root)
        KnowledgeSource.objects.bulk_create(
            [
                KnowledgeSource(
                    source_id=source["source_id"],
                    title=source["title"],
                    url=source["source_url"],
                    version=source.get("source_version") or "",
                    license_level=_license_level(source.get("license_status")),
                )
                for source in sources_data
            ],
            update_conflicts=True,
            update_fields=["title", "url", "version", "license_level"],
            unique_fields=["source_id"],
        )

        pending = []
        for data in documents_data:
            relative_path = data["path"]
            path = knowledge_root / relative_path
            raw = path.read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            expected_hash = manifest_hashes.get(relative_path)
            if expected_hash is None or digest != expected_hash:
                raise PortUnavailable(
                    f"Knowledge manifest verification failed for {relative_path}."
                )
            document, _ = KnowledgeDocument.objects.update_or_create(
                document_id=data["document_id"],
                defaults={
                    "domain_id": data["domain_id"],
                    "title": data["title"],
                    "language": data["language"],
                    "review_status": data["review_status"],
                    "corpus_path": relative_path,
                    "source_ids": data["source_ids"],
                    "content_sha256": digest,
                },
            )
            document.chunks.all().delete()
            for index, (text, section, source_id) in enumerate(
                _split_markdown(
                    raw.decode("utf-8"),
                    data["source_ids"],
                    chunk_chars=settings.M3_CHUNK_CHARS,
                    overlap_chars=settings.M3_CHUNK_OVERLAP_CHARS,
                )
            ):
                if source_id not in source_rows:
                    raise PortUnavailable(
                        f"Unknown source ID {source_id} in {relative_path}."
                    )
                source = source_rows[source_id]
                pending.append(
                    {
                        "document": document,
                        "chunk_index": index,
                        "section": section,
                        "content": text,
                        "source_id": source_id,
                        "url": source["source_url"],
                        "version": source.get("source_version") or "",
                    }
                )

        embeddings = _document_embeddings([item["content"] for item in pending])
        KnowledgeChunk.objects.bulk_create(
            [
                KnowledgeChunk(
                    document=item["document"],
                    chunk_index=item["chunk_index"],
                    section=item["section"],
                    content=item["content"],
                    source_id=item["source_id"],
                    embedding=embedding,
                )
                for item, embedding in zip(pending, embeddings, strict=True)
            ],
            batch_size=500,
        )
        return len(documents_data), len(pending)


def _verify_manifest(
    manifest_hashes: dict[str, str],
    metadata_root: Path,
) -> None:
    for metadata_name in ("sources.json", "documents.json"):
        relative = f"05_Metadata/{metadata_name}"
        expected = manifest_hashes.get(relative)
        actual = hashlib.sha256(
            (metadata_root / metadata_name).read_bytes()
        ).hexdigest()
        if expected is None or actual != expected:
            raise PortUnavailable(
                f"Knowledge manifest verification failed for {relative}."
            )


def _license_level(license_status: object) -> str:
    """Map only explicit corpus reuse statuses to the reusable level."""
    normalized = (
        license_status.strip().casefold() if isinstance(license_status, str) else ""
    )
    if normalized in {"reusable", "cleared_for_reuse"}:
        return LicenseLevel.REUSABLE
    return LicenseLevel.LINK_ONLY


def _split_markdown(
    markdown: str,
    default_source_ids: list[str],
    *,
    chunk_chars: int,
    overlap_chars: int,
) -> list[tuple[str, str, str]]:
    if chunk_chars < 100 or overlap_chars < 0 or overlap_chars >= chunk_chars:
        raise PortUnavailable("Knowledge chunking configuration is invalid.")
    lines = markdown.splitlines()
    if lines and lines[0].strip() == "---":
        try:
            end = lines.index("---", 1)
            lines = lines[end + 1 :]
        except ValueError as exc:
            raise PortUnavailable(
                "Knowledge document front matter is incomplete."
            ) from exc

    sections: list[tuple[str, list[str]]] = []
    section_path: list[str] = []
    paragraphs: list[str] = []
    for line in lines:
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if heading:
            if paragraphs:
                sections.append((" > ".join(section_path), paragraphs))
                paragraphs = []
            level = len(heading.group(1))
            section_path = section_path[: level - 1]
            section_path.append(heading.group(2).strip())
        elif line.strip():
            paragraphs.append(line.strip())
        elif paragraphs and paragraphs[-1] != "":
            paragraphs.append("")
    if paragraphs:
        sections.append((" > ".join(section_path), paragraphs))

    result = []
    for section, section_lines in sections:
        blocks = [
            block.strip()
            for block in re.split(r"\n\s*\n", "\n".join(section_lines))
            if block.strip()
        ]
        current = ""
        for block in blocks:
            pieces = _split_long_text(block, chunk_chars, overlap_chars)
            for piece in pieces:
                candidate = f"{current}\n\n{piece}".strip() if current else piece
                if len(candidate) <= chunk_chars:
                    current = candidate
                    continue
                if current:
                    result.append(_chunk_metadata(current, section, default_source_ids))
                overlap = current[-overlap_chars:] if overlap_chars and current else ""
                current = f"{overlap}{piece}".strip()
        if current:
            result.append(_chunk_metadata(current, section, default_source_ids))

    return result


def _split_long_text(text: str, chunk_chars: int, overlap_chars: int) -> list[str]:
    if len(text) <= chunk_chars:
        return [text]
    pieces = []
    start = 0
    while start < len(text):
        end = min(start + chunk_chars, len(text))
        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start:
                end = boundary
        pieces.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(start + 1, end - overlap_chars)
    return pieces


def _chunk_metadata(
    content: str,
    section: str,
    default_source_ids: list[str],
) -> tuple[str, str, str]:
    source_ids = list(dict.fromkeys(SOURCE_ID_PATTERN.findall(content)))
    source_id = source_ids[0] if source_ids else default_source_ids[0]
    return content, section, source_id


def _document_embeddings(texts: list[str]) -> list[list[float]]:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return [_local_embedding(text) for text in texts]
    model = os.environ.get("M3_GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
    vectors = []
    try:
        from google import genai
        from google.genai import types

        with genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=60_000,
                retry_options=types.HttpRetryOptions(attempts=2),
                client_args={"follow_redirects": False},
            ),
        ) as client:
            for start in range(0, len(texts), 50):
                batch = texts[start : start + 50]
                for attempt in range(3):
                    try:
                        response = client.models.embed_content(
                            model=model,
                            contents=batch,
                            config=types.EmbedContentConfig(
                                task_type="RETRIEVAL_DOCUMENT"
                            ),
                        )
                        break
                    except Exception as exc:
                        delay = _embedding_rate_limit_retry_delay(exc)
                        if delay is None or attempt == 2:
                            raise
                        logger.warning(
                            "Gemini embedding rate limit reached; retrying in "
                            "%.1f seconds (attempt %d/3).",
                            delay,
                            attempt + 1,
                        )
                        time.sleep(delay)
                embeddings = response.embeddings or []
                if len(embeddings) != len(batch):
                    raise PortUnavailable(
                        "Gemini embedding response did not match the input batch."
                    )
                vectors.extend([list(item.values) for item in embeddings])
    except PortUnavailable:
        raise
    except Exception as exc:
        detail = _provider_error_detail(exc, api_key)
        raise PortUnavailable(f"Gemini embedding request failed: {detail}") from exc
    return vectors


def _embedding_rate_limit_retry_delay(error: Exception) -> float | None:
    if getattr(error, "code", None) != 429:
        return None
    details = getattr(error, "details", None)
    if not isinstance(details, dict):
        return None
    error_details = details.get("error", details)
    if not isinstance(error_details, dict):
        return None
    retry_details = error_details.get("details", [])
    if not isinstance(retry_details, list):
        return None
    for item in retry_details:
        if not isinstance(item, dict) or not item.get("@type", "").endswith(
            "google.rpc.RetryInfo"
        ):
            continue
        retry_delay = item.get("retryDelay", "")
        if not isinstance(retry_delay, str):
            continue
        match = re.fullmatch(r"(\d+(?:\.\d+)?)s", retry_delay)
        if match:
            delay = float(match.group(1))
            return delay if 0 <= delay <= 60 else None
    return None


def _embedding(text: str, *, task_type: str) -> list[float]:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return _local_embedding(text)
    model = os.environ.get("M3_GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
    try:
        from google import genai
        from google.genai import types

        with genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(
                timeout=60_000,
                retry_options=types.HttpRetryOptions(attempts=2),
                client_args={"follow_redirects": False},
            ),
        ) as client:
            response = client.models.embed_content(
                model=model,
                contents=text,
                config=types.EmbedContentConfig(task_type=task_type),
            )
        if not response.embeddings:
            raise PortUnavailable("Gemini returned no embedding.")
        return list(response.embeddings[0].values)
    except PortUnavailable:
        raise
    except Exception as exc:
        detail = _provider_error_detail(exc, api_key)
        raise PortUnavailable(f"Gemini embedding request failed: {detail}") from exc


def _provider_error_detail(error: Exception, api_key: str) -> str:
    message = getattr(error, "message", None) or str(error)
    if not message:
        message = json.dumps(getattr(error, "details", None), ensure_ascii=False)
    return message.replace(api_key, "[redacted]")[:800]


def _local_embedding(text: str) -> list[float]:
    vector = [0.0] * EMBEDDING_DIMENSIONS
    for token in TOKEN_PATTERN.findall(text.casefold()):
        digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
        index = int.from_bytes(digest[:4], "big") % EMBEDDING_DIMENSIONS
        vector[index] += 1.0 if digest[4] & 1 else -1.0
    norm = math.sqrt(sum(value * value for value in vector))
    if norm:
        return [value / norm for value in vector]
    return vector


def _cosine(left: list[float], right: list[float]) -> float | None:
    if not right or len(left) != len(right):
        return None
    dot = sum(a * b for a, b in zip(left, right, strict=True))
    left_norm = math.sqrt(sum(value * value for value in left))
    right_norm = math.sqrt(sum(value * value for value in right))
    if not left_norm or not right_norm:
        return None
    return dot / (left_norm * right_norm)
