@AGENTS.md

# Quyết định kiến trúc · 2026-12-01

Ghi lại các quyết định chốt trong phiên làm việc ngày 2026-12-01. Đọc phần này
trước khi đụng vào giao diện, xác thực hay license.

## 1. Hướng sản phẩm: Meta Business (API chính thức)

- Sản phẩm phát hành mới chạy trên **Graph API chính thức của Meta**, chỉ làm việc
  với **Page và quảng cáo mà người dùng có quyền quản trị**: đọc bình luận, trả lời,
  ẩn, nhắn riêng (private reply), gắn lead, mẫu trả lời.
- **Groups API đã bị Meta gỡ khỏi mọi phiên bản từ 2024-04-22** (v19): không có
  đường chính thức để đăng hay bình luận vào nhóm. Đừng thiết kế tính năng nhóm
  trên API.
- Luồng comment theo URL page/nhóm bằng cookie (CommentLab hiện tại, `ui/`,
  `scripts/lab_server.py`, `workspace_lab.py`…) **nằm ngoài phạm vi sản phẩm có
  license này**. Không gộp vào luồng kích hoạt, không thêm bộ chuyển chế độ.

## 2. Standalone: không có server riêng

- Chạy được bằng một `CommentLab.exe` trên bất kỳ máy Windows nào. **Không có
  server của nhà phát triển** (không webhook, không token broker).
- Bình luận mới lấy bằng **polling** (`since` + batch request), nhịp 1–5 phút,
  tự giãn theo header hạn mức (`X-App-Usage`, `X-Business-Use-Case-Usage`).
  Máy tắt thì lần mở sau kéo bù theo `since`.
- Vẫn cần internet (Graph API). "Standalone" = không có server riêng phải vận hành,
  không phải offline.
- Xác thực Meta theo mô hình **BYO app**: mỗi người dùng tự tạo Meta app loại
  Business + **system user token không hết hạn** trong Business Settings, rồi dán
  token vào app. App không bao giờ chứa App Secret.
- Giả thuyết cần kiểm ở P0: với BYO app, **Standard Access** (cấp tự động cho người
  có vai trò trên app) là đủ, không cần App Review. Nếu sai, cả hướng phải xem lại.
- Quyền dự kiến (kiểm lại khi tạo token thật): `pages_show_list`,
  `pages_read_engagement`, `pages_read_user_content` (chưa chắc bắt buộc),
  `pages_manage_engagement`, `pages_manage_metadata`, `pages_messaging`,
  `ads_read`, `business_management`.
- Module của bản Meta (chỉ import nhau, không import module cookie/URL):
  - `meta_api.py`: client Graph, batch, phân loại lỗi.
  - `meta_poller.py`: poll theo `updated_time` của bài, quét lại bài cũ mỗi 3 vòng.
  - `meta_store.py`: SQLite một file, token niêm phong.
  - `secret_box.py`: DPAPI / mật khẩu chủ scrypt + AES-GCM, gói sao lưu `.clbak`.
  - `meta_paths.py`, `meta_config.py`: phiên bản app/UI, Graph version + ngày hết hỗ trợ, điền khi phát hành.
  - `license_core.py`, `google_oauth.py`.
  - `meta_app.py`: route API.
  - `local_http.py`: HTTP loopback + CSRF + CSP.
  - `meta_desktop.py` + `commentlab-entry.py`: cửa sổ Edge `--app`, `--smoke-test`.
  - `winsec.py`, `desktop_shell.py`: dùng chung với app cũ.
  - Cấp license: `tools/issue_license.py`. Build: `scripts/build_meta.py` (Nuitka, chặn module cookie).
  - UI: `ui-meta/`.
- Mã lỗi Graph cần phân loại: `190` token hết hạn/thu hồi, `10`/`200` thiếu quyền,
  `4`/`17`/`32`/`613` hạn mức, `368` bị tạm chặn.
- Chế độ dữ liệu: theo máy (`%LOCALAPPDATA%`, token khoá DPAPI) hoặc di động
  (`data\` cạnh exe, khoá bằng mật khẩu chủ, vì DPAPI không mang sang máy khác
  được). Xuất/nhập gói sao lưu mã hoá để chuyển máy.

## 3. License: mức 2 (Google + file ký số offline)

- **Không dùng server license** (kể cả dịch vụ bên thứ ba) ở giai đoạn này.
- Mã định danh dạng **`THN` + năm 4 số + số thứ tự 5 số**, ví dụ `THN202600001`.
  Mã chỉ là định danh, không phải bí mật.
- Nhà cung cấp giữ **khoá bí mật Ed25519**; app nhúng **khoá công khai**. Mỗi lần
  bán, script cấp license ký `{mã, gmail, ngày cấp, hạn dùng}` thành file `.lic`.
  Không liên quan chữ ký số/CA/eSign.
- Kích hoạt: **Đăng nhập Google** (mở trình duyệt hệ thống, OAuth installed-app +
  PKCE, không dùng webview nhúng) → **nạp file `.lic`** → app kiểm chữ ký, hạn, và
  email license == email Google. Không khớp thì không cho kích hoạt.
- Giới hạn đã chấp nhận của mức 2: không giới hạn số máy, không thu hồi được, không
  chặn "1 máy cùng lúc". Muốn có các thứ này phải lên mức 3 (dịch vụ license).
- Khoá bí mật không bao giờ vào repo. Lộ khoá = đổi cặp khoá + phát hành exe mới.
- Không thu thập/lưu số điện thoại; 2FA là của Google (nếu người dùng đã bật).
- Hiện Gmail + mã license của người mua trên thanh trạng thái (răn đe chia sẻ).
  Build bằng Nuitka thay PyInstaller để khó bung mã hơn.

## 4. Giao diện

- Phong cách **"F + Outlook"**: các ngăn sát nhau, đường kẻ 1px, không thẻ nổi;
  dải điều hướng trái (Hộp thư, Mẫu trả lời, Báo cáo, Tình trạng · dưới cùng:
  Hướng dẫn, Cài đặt); thanh trên có ô chuyển doanh nghiệp Meta + tìm kiếm (Ctrl+K);
  thanh trạng thái dưới đáy. (Báo cáo thêm ngày 2026-12-01.)
- CSP của server local cấm style inline: không viết `style="…"` trong `ui-meta/`;
  kích thước động gán bằng `element.style` sau render. Mật khẩu/token không bao giờ
  nằm trong HTML. Không render lại khi đang gõ dở (bộ gõ tiếng Việt).
- **Sáng/tối**: mặc định tối; đổi ở Cài đặt › Giao diện (Sáng / Tối / Windows),
  nút trên thanh trên cùng, Ctrl+Shift+L. Màu teal, font Segoe UI, control 32px,
  bo góc 4px.
- **Ít chữ, không câu thuyết minh** trên màn làm việc. Mọi hướng dẫn nằm ở mục
  **Hướng dẫn** trên thanh điều hướng.
- Luồng màn: **Kích hoạt → Kết nối Meta Business (5 bước) → Hộp thư bình luận**;
  thêm Mẫu trả lời, Báo cáo, Tình trạng, Cài đặt. Không có màn chọn chế độ.
- Tình trạng: token, quyền từng Page, phiên bản Graph API + ngày hết hỗ trợ, hạn
  mức, sao lưu, nhật ký.

## 5. Kế hoạch

- **P0**: tạo Meta app + system user token với một Page thử; `meta_api.py` tối
  thiểu (liệt kê Page, đọc, trả lời, ẩn bình luận); xác nhận giả thuyết Standard
  Access.
- **P1**: poller + SQLite + màn Hộp thư. **P2**: chế độ di động, sao lưu, trình
  kết nối trong app. **P3**: mẫu trả lời, nhắn riêng, báo cáo.
- License mức 2: script cấp `.lic` (chạy trên máy nhà cung cấp) + kiểm tra trong app.
- Tiến độ 2026-12-01:
  - Code cho P0–P3 và license đã xong, có test.
  - `ui-meta/` nối API thật, đã commit cùng `tests/ui_meta.test.cjs`.
  - Mockup hướng mở rộng (Tin nhắn Page, Tự động hoá theo từ khoá, Lead) đã vẽ,
    chưa có code. Phần Tin nhắn cần kiểm quyền đọc hộp thư bằng token thật trước.
- Còn lại:
  - Chạy `probe` bằng token thật để xác nhận Standard Access.
  - Tạo cặp khoá license, rồi dán `PUBLIC_KEY_B64`.
  - Tạo OAuth client Google loại Desktop.
  - Điền `GRAPH_SUNSETS`.
  - Build Nuitka (cần trình biên dịch C).

## 6. Repo

- Source được đẩy lên remote `personalapp`, branch `commentlab`. Branch local theo
  dõi `personalapp/commentlab`; hook `.git/hooks/post-commit` (local, không theo
  repo) tự push sau mỗi commit.
- Repo remote đang **public**: không commit thông tin cá nhân, token, khoá, cookie.
