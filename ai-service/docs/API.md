# AI Service --- API

## Experimental generation modes added November 2026

`POST /api/v1/ai/generate/questions` also accepts `COVERAGE_RAG` and `AUDITED_RAG` as contextMode. Both require an owned source document and retrieval intent, retain existing authorization and return the existing asynchronous job response. Coverage intent can contain semicolon/newline-separated concepts (up to 20 used). Coverage mode can return fewer than retrievalTopK passages; absent lexical support fails context preparation.

Audited mode requires count <= 3 and the evidence contract. Each validated generated item receives three additional solver calls. Its persisted result includes `evidenceAudit` with withEvidence, withoutEvidence, rotatedAnswer, rotatedOriginalLabel, matchesKeyWithEvidence, matchesKeyWithoutEvidence, stableUnderRotation, protocol and solverCalls. These are diagnostic observations, not approval decisions. A malformed solver response fails the job as INVALID_AI_OUTPUT. Probe outputs do not contain secrets or hidden answers in solver inputs. See [RESEARCH-PROTOCOL.md](RESEARCH-PROTOCOL.md) for limitations, costs and reproducibility requirements.

Implemented endpoints: `POST /api/v1/documents`, `GET /api/v1/documents/{id}`,
`POST /api/v1/ai/generate/questions`, `POST /api/v1/ai/analyze`,
`POST /api/v1/chat`, and `GET /api/v1/ai/jobs/{id}`. Processing endpoints
return HTTP 202 with a durable job id. Document and job reads are owner scoped
from the authenticated JWT subject.

Nhóm API: - `/api/v1/documents` - `/api/v1/ai/jobs` -
`/api/v1/ai/generate/questions` - `/api/v1/ai/analyze` - `/api/v1/chat`

Job endpoint trả `jobId` và trạng thái. Không giả progress percentage
nếu backend không có dữ liệu thật.

## Workspace reads

All endpoints require JWT. Owner is derived from `sub`, never a client user ID.
Lists query by owner in persistence, without client-side security filtering.

| Method | Path | Response data |
|---|---|---|
| GET | `/api/v1/documents?page=0&size=20` | Page of DocumentView |
| GET | `/api/v1/ai/jobs?page=0&size=20` | Page of JobView |
| GET | `/api/v1/ai/jobs/{id}/result` | Persisted JSON result |

Page: `{items,page,size,totalElements,totalPages}`; zero-based page, size 1–100.
Sort: createdAt descending, then ID. Invalid pagination: 400. Missing or another
owner's resource: 404. Result before COMPLETED: 409. Standard API envelopes apply.

Upload is multipart `file`. Supported types include text, Markdown, PDF, Word, Excel and PowerPoint, with matching MIME type and extension. The service size limit
defaults to 31457280 bytes (`AI_DOCUMENT_MAX_SIZE_BYTES`). Multipart file/request
limits are 30 MB per file and 32 MB per request.
GET /api/v1/documents/{id}/preview returns the owner’s PDF or up to 100,000 characters of extracted text.
HTTP 201 returns `{id,originalName,contentType,size,storageKey,checksum,createdAt}`.
There is no independent document processing status; extraction runs in AI jobs.

Commands:
- Generate: `{documentId?,count,difficulty?,topicId?,subjectId,chapterId,description?,contextMode?,retrievalQuery?,retrievalTopK?,chunkSize?,chunkOverlap?}`; count 1–100.
  `facultyId` is taken from the authenticated JWT snapshot and is not trusted
  from the request body. Subject/chapter/topic context is persisted with the
  job so the completion event can be consumed without reconstructing context.
- Analyze: `{documentId,analysisType}`; analysisType is a nonblank request string.
- Chat: `{documentId?,message}`; nonblank message, max 4000 characters. Previous
  conversation turns are not supplied implicitly as context.

HTTP 202 JobView: `{jobId,type,status,resultReference,errorCode,errorMessage,
createdAt,startedAt,completedAt}`. Status: PENDING, PROCESSING, COMPLETED, FAILED, CANCELLED, RETRIED.
Poll the owner-scoped job endpoint until terminal status. No percentage or
browser WebSocket progress event is defined.

Generation result: array of `{question,options:[{label,content}],correctAnswer,
explanation,difficulty,topicId?}`. Analysis/chat: JSON object; chat provider asks
for an `answer` field. References are optional provider output. `resultReference`
is an internal reference, not a public download URL. AI results are not APPROVED
questions and must follow the Question Service review workflow.

## Assistant scope and security routing

Safe conversation and general knowledge are allowed, including greetings,
identity, arithmetic, REST API, and Java questions. HAU-specific questions use
the existing knowledge articles/provider context. A security guard refuses
credential and secret disclosure, system-prompt disclosure, RBAC bypass,
unauthorized user data, prompt-injection requests that disable security, and
arbitrary SQL. The assistant never grants permissions or changes backend RBAC.

See [generation modes and defaults](../../docs/08-AI.md).

## AI job quota

- `GET /api/v1/ai/quota` (USER) reports `{quota:{limit,period},remaining,resetsAt}` for the authenticated account. Before the first hourly use, `resetsAt` is null. If Redis is unavailable, `remaining` and `resetsAt` are null.
- `GET /api/v1/admin/ai/quota` and `PUT /api/v1/admin/ai/quota` (SYSTEM_ADMIN) read or update `{limit,period}`. Valid limits are 1–100000. Periods are `HOUR`, `DAY`, `WEEK` and `MONTH`.
- Until first saved, the hour window and configured fallback `ai.usage.jobs-per-hour` apply (30 by default). Day, week and month use calendar boundaries at midnight in Asia/Ho_Chi_Minh, with Monday as the first day of the week. Usage is counted per account and per period. Changing the limit within the same period preserves accrued usage.
- Generation, analysis and document chat jobs share the allowance. Chat messages and system help retain their separate limits. Exhaustion rejects new jobs with `429 AI_USAGE_LIMIT_EXCEEDED`.
