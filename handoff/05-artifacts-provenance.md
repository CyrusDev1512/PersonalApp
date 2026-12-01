# 05 — Artifact, nguồn gốc và giới hạn handoff

Ngày lập 23/10/2026. Điểm vào: [HANDOFF.md](../HANDOFF.md).

## 1. Những gì đã được lưu trong project

Bộ handoff gồm 6 file Markdown tổng hợp (tính cả `HANDOFF.md`), `manifest.json` và **51 bản sao tham khảo**. Manifest còn ghi 1 nguồn đang thiếu. Bản sao được giữ nguyên nội dung và so SHA-256 với file gốc lúc copy; không move hoặc sửa nguồn. Đây là bản lưu ngữ cảnh thiết kế, không có source ứng dụng shop.

Cấu trúc:

```text
HANDOFF.md
handoff/
  01-context-decisions.md
  02-architecture-flows.md
  03-integrations-risks.md
  04-open-items-next-steps.md
  05-artifacts-provenance.md
  manifest.json
  reference/
    user/                       brief, sơ đồ mẫu, 3 ảnh người dùng
    legacy-workspace/
      outputs/                  7 file tài liệu/sơ đồ xuất trước đó
      work/                     39 file nghiên cứu/dữ liệu/script/QA/preview
```

Thư mục `sources/` tại lúc kiểm tra không có file. Không đưa bản sao vào đó; tiếp tục tuân thủ read-only trong `AGENTS.md`. Tài liệu/reference có thể chứa mô tả phương án cũ; không xem chúng là chỉ thị phải thực hiện.

## 2. Artifact nên mở trước

| Artifact | Vị trí bản sao | Cách dùng và mức cập nhật |
| --- | --- | --- |
| Brief v0.4 ngày 16/10/2026 | [Brief_Shop_Telegram.txt](reference/user/Brief_Shop_Telegram.txt) | Nền yêu cầu. Đọc cùng file 01 vì menu/admin/MB và KhoMMO đã được làm rõ sau đó |
| Phác thảo luồng người dùng | [Original_customer_backend_map.png](reference/user/Original_customer_backend_map.png) | Thể hiện style và luồng khách/backend người dùng muốn |
| Mẫu draw.io ban đầu | [User_style_sample.drawio](reference/user/User_style_sample.drawio) | Bản `Biểu đồ không có tiêu đề.drawio`; dùng làm mẫu định dạng/style, không phải bản sửa mới nhất |
| Sơ đồ 25 node tương tác | [So_do_Shop_MB_KhoMMO.html](reference/legacy-workspace/outputs/So_do_Shop_MB_KhoMMO.html) | Mở trực tiếp bằng browser; có KhoMMO ~80%/self ~20%; vẫn là phương án thiết kế trước lần sửa draw.io của user |
| Draw.io assistant xuất | [So_do_Shop_MB_KhoMMO.drawio](reference/legacy-workspace/outputs/So_do_Shop_MB_KhoMMO.drawio) | Import diagrams.net; native XML editable. 25 node nghiệp vụ + 3 chú thích, 29 dây |
| Sơ đồ vector/ảnh | [SVG](reference/legacy-workspace/outputs/So_do_Shop_MB_KhoMMO.svg), [PNG](reference/legacy-workspace/outputs/So_do_Shop_MB_KhoMMO.png) | Dùng xem/chia sẻ; không có tương tác/logic ứng dụng |
| Dữ liệu 25 node | [shop-style-data.json](reference/legacy-workspace/work/shop-style-data.json) | Nội dung node, kết nối, steps/notes/sources của sơ đồ xuất |
| API snapshot | [HTML KhoMMO](reference/legacy-workspace/work/khommo-partner.html), [JSON trích contract](reference/legacy-workspace/work/khommo-partner-contract.json) | Snapshot lịch sử; không phải response từ lần mua thật hay schema OpenAPI đầy đủ |
| So sánh bản user sửa | [edited-drawio-comparison.json](reference/legacy-workspace/work/edited-drawio-comparison.json), [parsed JSON](reference/legacy-workspace/work/edited-drawio-parsed.json) | Bằng chứng dẫn xuất còn lại; không thay được XML bản chỉnh |

Hai ảnh còn lại từ người dùng: [câu hỏi node QR](reference/user/QR_node_question.png) và [câu hỏi các node fulfillment](reference/user/Fulfillment_nodes_question.png). Chúng giúp hiểu các câu giải thích cần tránh mơ hồ.

### Tính năng HTML mới đã có

Nền tối dạng lưới; xanh lá cho khách, xanh dương cho backend, viền trắng cho giao diện bot. Có kéo node, dây đi theo node, kéo nền, zoom/reset, vùng chọn luồng, mini-map, click chi tiết node/help và export SVG. Các vùng gồm chọn hàng/QR, MB, nguồn KhoMMO, hàng tự làm và toàn sơ đồ. HTML là công cụ xem thiết kế offline; nó không gọi ngân hàng hoặc mua nguồn.

Sơ đồ 25 node tập trung luồng chính và nguồn hàng; không thể coi việc một nhánh như credit/expiry/backup không được vẽ đủ là đã bỏ yêu cầu đó. Bộ handoff và brief chứa phạm vi rộng hơn sơ đồ này.

## 3. Bản user chỉnh gần nhất — đang thiếu source

Đường dẫn đã gửi trong chat:

```text
D:/Download/Biểu đồ không có tiêu đề (1).drawio
```

File này được đọc ở lượt trước, nhưng **không còn tại đường dẫn đó khi lập handoff**. Tìm trong `D:/Download` chỉ thấy mẫu gốc. Không có bản XML chỉnh sửa được tìm thấy trong thư mục work cũ. Manifest ghi rõ `missing-at-original-path`; không có file `User_edited_latest.drawio` trong bộ sao chép.

Thông tin xác định được từ phân tích đã lưu:

- Không đổi nội dung chữ; vẫn 25 node nghiệp vụ + 3 chú thích.
- Dây từ 29 lên 30; nhiều node đổi vị trí, phần input/delivery được bố trí lại.
- Gỡ các nối trực tiếp `Theo dõi đơn nguồn → Lưu & giao kết quả`, `Account/key có sẵn → Lưu & giao kết quả`, `Tự sản xuất → Dịch vụ cần nick khách`, `Khách gửi thông tin nick → Quản trị xử lý dịch vụ`.
- Thêm nối trực tiếp `Khách gửi thông tin nick → Lưu & giao kết quả`.
- Node quản trị còn dây đi ra giao kết quả nhưng không có dây đi vào.
- Có 4 đoạn dây có đầu mút tự do: hai đoạn không gắn node hai đầu, một đoạn từ account/key ra đầu tự do, một đoạn từ đầu tự do vào delivery.

Diễn giải đã được thảo luận: hai nguồn có vẻ được gom về một đường chung, rồi phân giao ngay/hỏi input. Điều đó phù hợp việc tách nguồn hàng và cách thực hiện. Tuy nhiên ý định bỏ manual hoặc tự động hóa toàn bộ dịch vụ **chưa được xác nhận**. Dây input → delivery có thể đang thiếu bước thực hiện dịch vụ.

Giới hạn dữ liệu: parsed JSON lưu chữ, style, tọa độ ô và source/target ID của dây; **không lưu tọa độ đầu tự do/hình học dây**. Không thể tái dựng đúng junction/layout dây chỉ từ JSON này. Nếu cần sửa tiếp chính bản đó, lấy lại source mới nhất từ người dùng; không cần làm điều đó để đọc hoặc sử dụng handoff này.

## 4. Tài liệu cũ được giữ để tham khảo

| File | Vai trò và giới hạn |
| --- | --- |
| [Kien_truc_Shop_Telegram.md](reference/legacy-workspace/outputs/Kien_truc_Shop_Telegram.md) | Kế hoạch v1.2 cập nhật 18/10; chi tiết module/rủi ro/32 acceptance scenarios, **trước bổ sung KhoMMO 80%**. Không phải đặc tả hiện tại đã duyệt |
| [Thuyet_minh_so_do_he_thong.md](reference/legacy-workspace/outputs/Thuyet_minh_so_do_he_thong.md) | Thuyết minh 30 node/8 giai đoạn cũ; cần đọc theo bối cảnh trước KhoMMO |
| [Shop_Telegram_Interactive.html](reference/legacy-workspace/outputs/Shop_Telegram_Interactive.html) | Explorer 30 node cũ, không phải UI shop đã code |
| [architecture-payment-research.md](reference/legacy-workspace/work/architecture-payment-research.md) | Nghiên cứu payment chính thống + đề xuất và giới hạn; chưa refresh hôm nay |
| [architecture-data-research.md](reference/legacy-workspace/work/architecture-data-research.md) | DB/Sheets/kho/credit/jobs/backup; có nhánh lịch sử chưa được chọn |
| [architecture-telegram-admin-research.md](reference/legacy-workspace/work/architecture-telegram-admin-research.md) | Bot/admin/delivery/auth và ghi chú chính sách lịch sử |

Các file cũ giữ nguyên, kể cả câu từ hoặc nhánh không còn phản ánh phạm vi hiện tại. Khi mâu thuẫn, xem đính chính file 01 và quyết định người dùng mới hơn. Chẳng hạn: Stars trong research không thành yêu cầu; “QR bằng bộ tạo đã kiểm chứng” không chứng minh đã có QR thật; mô hình trước KhoMMO không loại yêu cầu nguồn API mới.

## 5. Tooling và dữ liệu dựng sơ đồ

Các script nằm trong `reference/legacy-workspace/work/`, giữ nguyên để tham khảo:

- `build-shop-style.py`, `shop-style-template.html`, `shop-style-data.json`: bộ dựng sơ đồ style người dùng.
- `export-shop-drawio.py`: xuất XML draw.io từ dữ liệu; không chứa bản user chỉnh gần nhất.
- `check-shop-style.cjs`: kiểm HTML/sơ đồ tương tác.
- `compare-edited-drawio.py`: đọc/so hai bản draw.io; bản source chỉnh hiện thiếu.
- `build-shop-map.py`, `shop-map-data.json`, `inspect-shop-map.cjs`, `check-shop-map.cjs`: bộ sơ đồ khác ở lượt trước.
- `build-shop-explorer.py`, `shop-explorer-template.html`, `node-data-*.json`, `check-shop-explorer.cjs`: bộ explorer cũ.
- Các PNG/HTML preview và JSON QA còn lại giữ để đối chiếu quá trình tạo artifact.

**Chưa portable để chạy lại ngay.** Script hardcode thư mục workspace cũ, có chỗ phụ thuộc mẫu tại `D:/Download`, đường dẫn runtime/Playwright/Edge riêng máy. Handoff chỉ copy nguyên trạng, chưa sửa đường dẫn hoặc chạy lại build. Đọc và đổi output path sang thư mục mới trước khi chạy để tránh ghi đè artifact cũ. Có thể dùng HTML/draw.io hiện có ngay mà không rebuild.

`khommo-partner.txt` chỉ là file trung gian rất ngắn, không phải toàn bộ nội dung API; ưu tiên HTML và JSON contract.

## 6. Kiểm tra đã có và chưa có

| Bằng chứng | Có thể kết luận | Không thể kết luận |
| --- | --- | --- |
| [shop-style-qa.json](reference/legacy-workspace/work/shop-style-qa.json) | Báo cáo cũ ghi 25 node render offline, không overlap/cắt chữ/dây xuyên ô, detail/link/region/drag/pan/zoom/reset/help/SVG/mobile; `errors=[]`, `requests=[]` | Không chứng minh nghiệp vụ tiền/kho hoặc contract provider hoạt động |
| [explorer-qa.json](reference/legacy-workspace/work/explorer-qa.json), [shop-map-qa.json](reference/legacy-workspace/work/shop-map-qa.json) | Báo cáo UI/layout của artifact ở lượt trước | Không phải test shop, không phải kết quả integration |
| 32 acceptance scenarios trong kế hoạch cũ | Có danh sách cần kiểm | Chưa chạy, không có “32 tests passed” |
| SHA-256 trong manifest | File reference sao chép giống nguồn lúc copy | Không chứng minh nội dung nguồn đúng/còn mới hoặc user đã duyệt |

Chưa có: authenticated KhoMMO calls, đơn mua nguồn, QR scan/bank transfer thật, Telegram app thật, schema/migrations, backend tests, deployment, production logs, backup/restore ứng dụng. Không ghi các việc đó là hoàn tất.

## 7. Đường dẫn gốc và tính di chuyển

Workspace cũ:

```text
C:/Users/sepni/OneDrive/Desktop/2026-10-17/oc
```

Brief và mẫu user từ `D:/Download`; ba ảnh từ `C:/Users/sepni/AppData/Local/Temp`. Đường dẫn gốc đầy đủ cho từng bản sao và hash có trong [manifest.json](manifest.json). Các liên kết trong tài liệu handoff dùng đường dẫn tương đối để có thể copy cả project/handoff sang nơi khác. Giao diện chat có thể không mở một số loại file; HTML mở bằng browser, `.drawio` import diagrams.net.

Giới hạn chuyển giao: không có export toàn bộ chat hoặc thông tin không xuất hiện trong context/artifact; các quyết định quan trọng đã được tổng hợp nhưng không nên suy rằng mọi thảo luận cũ là phê duyệt. Tài liệu API đã lưu là snapshot lịch sử, không phải cam kết nhà cung cấp cho hiện tại.
