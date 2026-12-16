# AGENTS.md — DatSân

Hướng dẫn dành cho AI coding agents và thành viên phát triển **DatSân — Sports Booking & Amateur Tournament Management System**. Áp dụng từ thư mục gốc cho toàn bộ repository. Đọc thêm hướng dẫn chuyên biệt ở thư mục con (nếu có) trước khi sửa file trong phạm vi đó.

## 1. Project context

- Đồ án Software Engineering: tìm kiếm và đặt sân thể thao, quản lý vận hành sân, quản lý giải đấu phong trào.
- Phạm vi: demo cục bộ phục vụ môn học; dữ liệu mẫu là hư cấu; thanh toán chỉ mô phỏng. Không tự mở rộng thành sản phẩm production, tích hợp thanh toán thật hoặc thêm nghiệp vụ ngoài phạm vi.
- Stack cố định: React 18 + TypeScript + Vite; Python + FastAPI + Pydantic; SQLAlchemy + Alembic; PostgreSQL 16; JWT + RBAC; Docker Compose + Nginx; pytest.
- Phương pháp: **Brownfield Spec-Driven Development (SDD)**. Prototype đã có trước baseline đặc tả ngày 27/11/2026. Không viết lại hệ thống từ đầu hoặc mô tả sai lịch sử phát triển.
- Repo chính thức: `https://github.com/akira-aswell/sports-booking-management-system`.
<<<<<<< HEAD
- Prototype tham khảo: `https://github.com/lehung20306/sports-booking-management-system`. Chỉ import code từ nguồn này khi có phạm vi, dependency và sự chấp thuận rõ ràng; không coi prototype là trạng thái hiện tại của repo chính thức.
=======
>>>>>>> ddbd729 (docs: update AGENTS.md instructions)

### Sprint boundaries

| Sprint | Phạm vi | Use cases |
|---|---|---|
| 1 | Tài khoản, JWT/RBAC, tìm sân, quản lý sân, giờ mở cửa/bảo trì, danh mục môn | UC-001–006, UC-016 |
| 2 | Booking, duyệt/từ chối, hủy/đổi lịch, thanh toán demo, thông báo | UC-007–011; mở rộng UC-005/006 |
| 3 | Đội, đăng ký giải, round robin/knockout, xếp lịch, điểm/BXH, Admin dashboard, CI/regression | UC-012–015, UC-017 |

**Luôn xác minh branch, commit, router, page, migration và test hiện tại.** Snapshot dùng để soạn hướng dẫn này là bản tích hợp Sprint 2: `backend/app/main.py` mount auth/sports/courts/bookings/notifications; `frontend/src/App.tsx` có organizer placeholder và admin catalog cơ bản. Sprint 3 có thể đã tiến triển sau snapshot; không tự giả định hoàn thành hay còn thiếu. Có bảng hoặc model không đồng nghĩa chức năng đã tích hợp/nghiệm thu.

## 2. Source of truth — đọc trước khi làm

Đọc có chọn lọc các file liên quan đến task, không sửa hàng loạt tài liệu không liên quan.

| File / thư mục | Vai trò |
|---|---|
| `specs/README.md`, `specs/PROJECT_SCOPE.md` | Index, actor, scope và giới hạn |
| `specs/user-stories/SPRINT_*.md` | Backlog theo Sprint |
| `specs/business-requirements/BR-*.md` | Business requirements (BR) |
| `specs/use-cases/UC-*.md` | Use case, pre/postconditions, luồng chính/ngoại lệ, acceptance criteria (AC), test ID |
| `specs/BUSINESS_RULES.md`, `specs/DATABASE_RULES.md` | Quy tắc nghiệp vụ và data invariants |
| `specs/API_CONTRACTS.md`, `specs/UI_SPECIFICATIONS.md` | Hợp đồng API và hành vi UI |
| `specs/NON_FUNCTIONAL_REQUIREMENTS.md`, `specs/OPEN_DECISIONS.md` | Yêu cầu chất lượng, chính sách chưa chốt |
| `specs/entities/`, `specs/diagrams/` | Entity model và sơ đồ |
| `docs/adr/` | Architectural Decision Records (ADR); lý do, lựa chọn khác, đánh đổi, trạng thái phê duyệt |
| `docs/sdd/WORKFLOW.md`, `docs/sdd/AI_CONTEXT.md` | Quy trình SDD và context bàn giao AI |
| `docs/sdd/TEST_PLAN.md`, `docs/sdd/TEST_CASES.md` | Kế hoạch QA và TC theo AC |
| `specs/TRACEABILITY_MATRIX.csv`, `specs/TRACEABILITY_MATRIX.md` | BR → UC → AC → TC → code → evidence/result |
| `docs/sdd/TEST_EXECUTION_LOG.md`, `docs/sdd/REVIEW_LOG.md` | Kết quả chạy thật và quyết định review |
| `docs/sdd/SOURCE_REFERENCES.md`, `docs/sdd/SPRINT_2_INTEGRATION.md` | Nguồn prototype, dependency và kế hoạch tích hợp |
| `docs/DEMO_AND_QA.md`, `docs/sdd/POSTGRES_VERIFICATION.md` | Runbook demo và kiểm chứng PostgreSQL |

Baseline có 7 BR, 17 UC, 76 AC/TC và 7 ADR. Đây là số liệu từ snapshot, không phải số liệu cố định hay chứng nhận nghiệm thu. Đặc tả tái dựng và ADR đề xuất phải được review; hành vi đã tồn tại trong code không mặc nhiên là yêu cầu đúng.

**Khi mâu thuẫn:** nêu file/ID và hành vi khác nhau, kiểm tra `OPEN_DECISIONS.md` và review log. Ưu tiên đặc tả/quyết định đã được thống nhất. Nếu policy chưa rõ hoặc thay đổi hành vi, hỏi người phụ trách trước khi implement; không tự phê duyệt hoặc hạ kỳ vọng cho khớp code. Cập nhật spec/AC và decision sau khi thống nhất.

## 3. Mandatory SDD workflow

1. **Inspect** — kiểm tra `git status --short`, branch, HEAD và file liên quan; bảo toàn thay đổi chưa commit của người dùng. Xác định BR/UC/AC/TC, ADR, business rules, open decisions và Sprint. Chỉ dùng ID đã có hoặc ID mới được thống nhất.
2. **Specify / clarify** — với hành vi mới hoặc thay đổi nghiệp vụ, cập nhật đặc tả trước khi đổi code sau khi BA/tech lead thống nhất. AC cần quan sát được (Given–When–Then), bao gồm quyền, input không hợp lệ, conflict và trạng thái sau thất bại. Nếu thiếu quyết định có ảnh hưởng đến hành vi, dừng phần đó để hỏi; vẫn có thể phân tích hoặc làm phần không phụ thuộc.
3. **Plan** — nêu file chính xác cần sửa, dependency, ảnh hưởng API/UI/DB, AC/TC, rủi ro, kế hoạch test/migration. Không đưa plan đã tạo vào review log như một approval.
4. **Implement** — thay đổi nhỏ nhất đáp ứng spec đã thống nhất; giữ module, API contract, data integrity và cách viết hiện có. Không chỉnh file unrelated, không reformat toàn repo; không thay stack hoặc thêm dependency lớn khi chưa được duyệt.
5. **Verify** — test theo AC (positive, negative, edge cases, permission, transaction); kiểm tra diff, build, migration và browser flow phù hợp. Nếu không chạy được thì ghi NOT RUN/BLOCKED kèm lý do; không tự sửa test để che lỗi.
6. **Trace / review** — cập nhật matrix CSV và Markdown nhất quán khi có thay đổi phạm vi hoặc evidence; cập nhật tài liệu API/UI/ERD/rules, TC, log tương ứng nếu cần. PR liên kết UC/AC/TC và ADR, kết quả thực tế, reviewer và rủi ro còn lại. Chỉ merge qua quality gate hoặc ngoại lệ được người có trách nhiệm chấp thuận.

### Definition of Ready

- Actor, goal, precondition, business rules, main/alternative flows, AC có thể kiểm thử rõ ràng.
- Scope, dependencies, tác động và rủi ro được xác định; open decisions ảnh hưởng đến task đã được thống nhất.

### Definition of Done

- Spec được review, implementation đúng phạm vi, code thực sự được review/merge.
- Test bắt buộc và regression liên quan pass hoặc ngoại lệ được chấp thuận rõ; có evidence, không còn lỗi critical chưa xử lý.
- Traceability và tài liệu cập nhật, tích hợp có thể tái lập. Agent không tự tuyên bố DoD đạt chỉ vì đã viết code.

## 4. Architecture and implementation rules

### Repository map

- Frontend: `frontend/src/App.tsx` (routing), `auth.tsx` (auth state), `api.ts` (HTTP client), `types.ts`, `components/`, `pages/`, `styles.css`.
- Backend: `backend/app/main.py` (FastAPI routers), `api/` (endpoints), `core/security.py` (JWT/RBAC), `schemas.py` (Pydantic), `models.py` (ORM), `db/session.py`, `services/scheduling.py`, `seed.py`.
- DB: `backend/alembic/versions/0001_initial.py`, `0002_complete.py` và migration mới nếu cần.
- QA/ops: `backend/tests/`, `scripts/`, `postman/`, `compose.yaml`, Dockerfiles, `backend/entrypoint.sh`, `frontend/nginx.conf`.

### Frontend and API

- Giữ React/TypeScript và component dùng chung; dùng `api.ts` gửi request qua `/api`, bearer token khi cần, xử lý loading/empty/error và HTTP status; đồng bộ type với response schema.
- Giữ navigation/RequireRole phù hợp actor; ẩn nút ở UI không thay thế quyền ở backend.
- FastAPI router + Pydantic schemas + SQLAlchemy session. Tái sử dụng service dùng chung cho logic lịch thay vì duplicate.
- Giữ API contract (route, method, payload, status, semantics). Nếu breaking change cần review, cập nhật client/spec/test đồng thời.
- Backend xác thực JWT, active account, role và quyền sở hữu resource. Public registration chỉ PLAYER/OWNER; không cho người dùng tự đăng ký quyền Admin/Organizer. Không tin role/price/ownership do client khai báo.
- Theo từng endpoint: 401 chưa xác thực, 403 thiếu quyền, 404 không tìm thấy hoặc resource cần ẩn, 422 dữ liệu không hợp lệ, 409 xung đột. Không đổi error contract hoặc leak private data.

### Booking, scheduling and database invariants

Tham chiếu RULE-005–013, DB-05–09, UC-006–011, ADR-004 và `backend/app/services/scheduling.py`. Không phá các đặc tính này khi mở rộng Sprint 3:

- Thời gian request có timezone; UTC để lưu/so sánh, `Asia/Ho_Chi_Minh` cho lịch địa phương. Kiểm future slot, duration dương, tối đa 4 giờ, minimum theo sân, bội số 30 phút, cùng ngày Việt Nam, giờ mở cửa và maintenance theo rule.
- Dùng **`court_allocations`** chung cho booking và match; đúng một `booking_id` hoặc `match_id`; start < end; `active` quyết định chiếm dụng. Không tạo lịch song song bỏ qua shared allocation.
- Khóa row sân qua `lock_court` trước kiểm tra/ghi lịch; dùng `check_interval` và PostgreSQL GiST exclusion constraint `no_active_allocation_overlap` trên `court_id` + `tstzrange(start_at,end_at,'[)')`, WHERE active, với `btree_gist`. Không thay constraint bằng precheck đơn thuần.
- Giữ buffer trong allocation; fee tính theo thời lượng đặt thực tế bằng Decimal, không tính phí buffer. Khoảng nửa mở `[start,end)` cho phép kề nhau khi buffer = 0.
- Tạo booking PENDING giữ slot ngay, payment UNPAID và notification owner cùng transaction. Conflict phải rollback và trả 409; không để dữ liệu ghi dở. Reject/cancel hợp lệ giải phóng allocation; reschedule xác thực slot mới, quyền, trạng thái/payment và tính lại phí theo spec.
- Booking và payment là trạng thái độc lập. Demo payment chỉ lưu reference/marker; không tự chuyển tiền, hoàn tiền, auto-complete hoặc thêm trạng thái khác.
- Khi triển khai match scheduling, kiểm tra quyền, môn, ngày giải, đội và occupancy theo UC-014/RULE-017. Test booking–match, match–match và booking–booking; không coi test booking đã đủ chứng minh giải đấu.
- Không tự giải quyết OD-01 (expiry PENDING), OD-02 (reschedule sau start), OD-03 (buffer ngoài giờ/bảo trì), OD-04 (start off-grid), OD-05 (team conflict khác giải), OD-07 (payment policy), OD-08 (inactive sport) nếu policy chưa được chốt. Kiểm OD-06/09 theo repo thực tế.
- Preserve migration đã áp dụng; schema change phải có revision Alembic mới được review. Không dùng `create_all` thay migration runtime, không reset DB hoặc xóa dữ liệu để làm test pass.

## 5. Build, run and verify

Lệnh mẫu PowerShell trong VS Code trên Windows. Đọc README, compose và scripts hiện tại để xác nhận trước khi chạy; điều chỉnh theo OS. Không báo đã chạy khi chỉ đưa lệnh. Local demo mặc định: UI http://localhost:5173, API http://localhost:8000, Swagger http://localhost:8000/docs, health /api/health; xác nhận port thực tế qua Compose.

### Local stack (repo root)

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
docker compose config --services
docker compose up --build -d
docker compose ps
docker compose logs --tail 80 backend
docker compose exec backend alembic current
Invoke-RestMethod http://localhost:8000/api/health
```

Entrypoint chạy migration, seed và Uvicorn. Giữ volume DB. Dùng `.env.example` làm mẫu, không overwrite `.env` đang sử dụng. Giữ shell script LF theo `.gitattributes` (`*.sh text eol=lf`). Không ghi cứng vị trí Docker Desktop/ổ đĩa vào source.

### Backend regression (từ repo root)

```powershell
Push-Location backend
if (-not (Test-Path .venv)) { py -m venv .venv }
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
Pop-Location
```

Chọn test node/file phù hợp nếu chỉ thay đổi một UC; chạy full regression trước gate khi đủ module. Snapshot có `tests/test_sprint1.py` và `tests/test_sprint2_integration.py`; kiểm file thực sự có trước khi gọi. SQLite fixture trong `conftest.py` không chứng minh PostgreSQL constraint, migration hoặc concurrency.

### Frontend build (từ repo root)

```powershell
Push-Location frontend
if (Test-Path package-lock.json) { npm ci } else { npm install }
npm run build
Pop-Location
```

Không push lockfile/dependency churn không liên quan. Kiểm thử browser theo `docs/DEMO_AND_QA.md` khi UI hoặc luồng end-to-end bị ảnh hưởng.

### PostgreSQL concurrency — UC-007-AC-03 / TC-007-03

- Đọc `docs/sdd/POSTGRES_VERIFICATION.md` và `docs/sdd/DB_VERIFICATION.sql`. Xác nhận DB PostgreSQL thật, Alembic revision, extension và constraint.
- Chỉ sử dụng stack local với dữ liệu demo; script tạo booking thật trong DB demo. Chọn sân active có slot 18:00–19:00 tương lai còn trống, đúng múi giờ và không conflict; hỏi trước nếu môi trường không phải demo riêng.
- Chạy `py scripts/verify_pg_concurrency.py --base http://127.0.0.1:8000/api --court <court_id> --workers 50 --date <YYYY-MM-DD>` sau khi thay placeholder bằng giá trị hợp lệ. Không dùng lại ngày test cũ.
- **Kỳ vọng:** 1 HTTP 201, 49 HTTP 409, đúng 1 allocation active cho slot thử, không có cặp active overlap. Xác minh thêm SQL/evidence độc lập; 409 là hành vi mong đợi.
- Lưu output thật, commit SHA, môi trường, phiên bản DB/migration, interval, counts, booking ID, SQL evidence, reviewer. Hủy booking thử qua endpoint được phép sau khi lưu evidence nếu phù hợp.

## 6. Git, security and evidence

- Trước khi edit: xác minh branch/HEAD và working tree; tôn trọng thay đổi của người khác. Không tự checkout/rebase/reset/force-push/merge, không push lên GitHub hoặc tạo commit nếu chưa được yêu cầu.
- Repo chính thức và prototype có lịch sử riêng. Khi import, ghi nguồn thật và lý do; không tạo commit rỗng, backdate hoặc chia nội dung để giả đóng góp.
- Format commit khi được yêu cầu: `feat(UC-014): schedule tournament matches`, `fix(UC-009): enforce approved reschedule policy`, `test(UC-007): verify overlapping slots`, `docs(UC-007): update acceptance criteria`, `chore(import): integrate reviewed source modules`. Chỉ commit thay đổi thực tế; dùng PR template hiện có, bổ sung ID/evidence.
- Không chạy `docker compose down -v`, `docker volume rm`, lệnh DROP/TRUNCATE hoặc xóa/reset dữ liệu khi chưa có yêu cầu và xác nhận rõ môi trường, dữ liệu, mục đích. Không dùng destructive Git commands để bỏ thay đổi người dùng.
- Không đọc/in/push secrets không cần thiết (.env thật, JWT, password, token, private data). Dữ liệu và credentials demo chỉ dùng local được phép; không dùng mặc định demo cho production.
- Không bịa test PASS, coverage, approval, PR, commit, screenshot hay bằng chứng. Phân biệt **expected / observed / partial / NOT RUN / failed / blocked**. Log cũ không chứng minh lần chạy hiện tại; test plan không phải test result. Không suy diễn % hàng matrix PASS là % hoàn thành dự án. Không đổi trạng thái PASS nếu không có assertion và evidence tương ứng.

## 7. Team ownership and reporting

Phân công tham chiếu (không phải lịch sử đóng góp hoặc approval):

| Thành viên | Vai trò | Phạm vi tư vấn/review |
|---|---|---|
| Khánh | Leader / Architecture | Scope, ADR, tích hợp, technical review |
| Hùng | Database | ERD, migration, allocation, PostgreSQL evidence |
| Tuấn | Backend | API, JWT/RBAC, nghiệp vụ |
| Vinh | Frontend | UI spec, page, client integration |
| Vũ | Fullstack / Booking | Booking lifecycle, integration |
| Khoa | BA / QA | Requirements, AC/TC, traceability, QA evidence |

Hỏi người phụ trách khi task có chính sách chưa chốt; không tự nhận thay họ đã duyệt. Khi bàn giao hoặc trả lời, mặc định dùng tiếng Việt rõ ràng, giữ technical identifiers tiếng Anh và chỉ rõ đường dẫn file. Tuân thủ ngôn ngữ/code style hiện có.

### Output checklist for agents

Mỗi task triển khai cần báo cáo ngắn gọn:

- **Scope:** BR/UC/AC/TC và ADR/rule liên quan; giả định hoặc quyết định được xác nhận.
- **Changes:** danh sách file đã sửa/thêm và lý do; nguồn import nếu có.
- **Verification:** lệnh thực sự đã chạy, exit/result, môi trường và evidence; liệt kê test chưa chạy hoặc lỗi còn tồn tại.
- **Documentation / traceability:** cập nhật gì, gì còn pending, có cần reviewer nào không.
- **Next steps:** rủi ro, việc cần người dùng làm tiếp; nếu được yêu cầu commit/push thì ghi branch, commit message, SHA/PR đã xác minh. Không nói đã push/merge nếu chưa thực hiện.
