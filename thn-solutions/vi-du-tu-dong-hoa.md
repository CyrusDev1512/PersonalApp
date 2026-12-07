# Ví dụ tự động hóa có AI, theo ngành

Mỗi dòng đi theo khung: **Khi có chuyện X → AI làm gì → hệ thống tự làm Y**.
Cột "AI làm gì" là phần thật sự cần đến AI (đọc ảnh, hiểu chữ, đoán, viết). Phần không có AI chỉ là luật thường.
Đánh dấu ★ là ví dụ có nguồn trên mạng, còn lại là biến thể suy ra cho bối cảnh Việt Nam.
Số liệu trong nguồn phần lớn do nhà cung cấp tự công bố, không đưa lên demo.

## 1. Bán hàng online
| Khi | AI làm gì | Tự làm |
|---|---|---|
| Khách chuyển khoản, gửi ảnh bill vào Messenger/Zalo | Đọc ảnh bill: số tiền, nội dung, thời gian; khớp với đơn | Xác nhận đơn, nhắn khách "đã nhận tiền", báo kho đóng gói |
| Khách nhắn hỏi giá, hỏi ship lúc 2 giờ sáng | Hiểu câu hỏi, tra giá và tồn kho | Trả lời ngay, chốt đơn hoặc hẹn nhân viên gọi |
| Đơn giao thành công | – | Gửi hóa đơn điện tử + lời cảm ơn qua Zalo, 7 ngày sau nhắc mua lại |
| Đơn bị hoàn | Đọc lý do hoàn từ hãng vận chuyển, phân loại | Ghi sổ, báo sale gọi lại khách |

## 2. Kho và nhập hàng
| Khi | AI làm gì | Tự làm |
|---|---|---|
| Hàng về kho, nhân viên chụp phiếu giao hàng ★ | Đọc phiếu: mã hàng, số lượng, so với đơn đặt | Cộng tồn kho, báo lệch số, mở bán các đơn đang chờ hàng |
| Tồn kho xuống dưới ngưỡng ★ | Dự báo bao giờ hết theo tốc độ bán | Tạo đơn đặt nhà cung cấp, chờ chủ duyệt rồi gửi |
| Đơn mới đặt trên web ★ | – | Trừ tồn kho ngay, khóa bán khi hết |

## 3. Kế toán và chứng từ
| Khi | AI làm gì | Tự làm |
|---|---|---|
| Hóa đơn PDF/XML đến email ★ | Đọc hóa đơn, trích nhà cung cấp, số tiền, VAT | Ghi vào sổ/Excel, báo Zalo kế toán ★ |
| Shipper gửi ảnh hóa đơn thu tiền qua WhatsApp/Zalo ★ | Đọc ảnh, trích số liệu | Sau khi duyệt, tạo phiếu thu và gửi PDF lại ★ |
| Cuối ngày có sao kê ngân hàng | Khớp từng giao dịch với đơn/hóa đơn | Đánh dấu đã đối soát, liệt kê khoản lệch |

## 4. Nhà hàng, quán cà phê
| Khi | AI làm gì | Tự làm |
|---|---|---|
| Khách đặt bàn ★ | – | Nhắn xác nhận, nhắc trước 24 giờ và 2 giờ, khách bấm "không đến" thì nhả bàn ★ |
| Nguyên liệu sắp hết trước cuối tuần ★ | Dự báo lượng bán theo ngày, mùa | Đặt hàng nhà cung cấp tự động ★ |
| Khách chấm 1–5 sao sau bữa ăn ★ | Viết câu trả lời theo giọng quán ★ | 4–5 sao mời đánh giá Google, 1–3 sao chuyển riêng cho chủ ★ |

## 5. Phòng khám, spa, nha khoa
| Khi | AI làm gì | Tự làm |
|---|---|---|
| Khách khám xong ★ | – | Gửi phiếu hài lòng, ghi điểm vào hồ sơ ★ |
| Đến lịch tái khám | – | Nhắn nhắc, cho chọn giờ, ghi vào lịch bác sĩ |
| Bác sĩ nói trong lúc khám ★ | Nghe và viết thành bệnh án nháp ★ | Bác sĩ chỉ đọc lại và ký |

## 6. Bất động sản
| Khi | AI làm gì | Tự làm |
|---|---|---|
| Mỗi sáng ★ | Chấm điểm hàng nghìn khách tiềm năng theo hành vi ★ | Gửi mỗi môi giới danh sách nên gọi hôm nay ★ |
| Khách để lại số trên quảng cáo | Đọc nhu cầu (mua/thuê, tầm giá, khu vực) | Chia cho đúng môi giới, gửi 3 căn phù hợp qua Zalo |

## 7. Khách sạn, homestay
| Khi | AI làm gì | Tự làm |
|---|---|---|
| Khách nhắn hỏi trước ngày đến ★ | Trả lời như lễ tân, đa ngôn ngữ ★ | Gửi hướng dẫn nhận phòng, mã cửa |
| Khách trả phòng | – | Báo buồng phòng dọn, mở bán lại phòng |

## 8. Giáo dục, trung tâm
| Khi | AI làm gì | Tự làm |
|---|---|---|
| Học viên nộp hồ sơ ★ | Đọc giấy tờ, kiểm tra thiếu gì ★ | Báo học viên bổ sung, theo dõi trạng thái hồ sơ ★ |
| Học viên vắng 2 buổi liền | – | Nhắn phụ huynh, báo giáo viên chủ nhiệm |

## 9. Nhân sự
| Khi | AI làm gì | Tự làm |
|---|---|---|
| Có nhân viên mới ★ | Viết lời chào và lịch tuần đầu riêng cho từng người ★ | Tạo tài khoản, thêm vào nhóm, đặt lịch đào tạo ★ |
| Nhận CV | Đọc CV, so với yêu cầu | Xếp hạng, hẹn phỏng vấn người đạt |
| Cuối tháng | – | Lấy chấm công, tính lương, gửi phiếu lương từng người |

## 10. Giao vận
| Khi | AI làm gì | Tự làm |
|---|---|---|
| Tài xế chụp ảnh giao hàng | Kiểm ảnh có hàng, có người nhận/địa chỉ | Chuyển đơn sang "đã giao", gửi ảnh cho khách |
| Đơn trễ so với dự kiến ★ | Dự báo trễ theo tuyến ★ | Báo khách trước, đề xuất đổi tuyến |

## Nguồn
- Shopify, AI in retail (dự báo tồn kho, Shopify Flow): https://www.shopify.com/enterprise/blog/ai-in-retail
- Built In, AI trong chuỗi cung ứng: https://builtin.com/artificial-intelligence/ai-supply-chain-logistics
- Sapo, tự động hóa quy trình (kiểm kho khi có đơn): https://www.sapo.vn/blog/tu-dong-hoa-quy-trinh
- n8n hóa đơn PDF/XML → Excel → báo Zalo: https://lilys.ai/notes/vi/n8n-automation-20251216/automate-n8n-ai-pdf-excel-outlook-invoices
- Kho mẫu n8n (hóa đơn, WhatsApp): https://github.com/enescingoz/awesome-n8n-templates
- Wati + n8n cho WhatsApp: https://support.wati.io/en/articles/15095633-ready-to-use-wati-and-n8n-templates-for-whatsapp-automation
- Nextiva, AI cho nhà hàng (tự đặt hàng): https://www.nextiva.com/blog/ai-for-restaurants.html
- DoorDash, AI cho nhà hàng: https://merchants.doordash.com/en-us/blog/ai-technology-for-restaurants
- Nhắc đặt bàn và đánh giá: https://www.lilachbullock.com/how-restaurants-use-ai-automation-bookings-reviews/ và https://dev.to/automate_ai/restaurant-automation-from-reservations-to-reviews-42am
- SevenRooms, AI trả lời đánh giá: https://sevenrooms.com/blog/how-to-use-ai-agents-in-restaurants/
- Zapier, ví dụ tự động hóa AI (bất động sản Rush Home): https://zapier.com/blog/ai-automation-examples/
- Hiver, tự động hóa y tế: https://hiverhq.com/blog/healthcare-workflow-automation
- Upwork, AI cho phòng khám: https://www.upwork.com/resources/ai-automation-for-healthcare
- ColorWhistle, ASU tự động hóa tuyển sinh: https://colorwhistle.com/ai-workflow-case-studies/
- Zapier, tự động hóa nhân sự và Laudable: https://zapier.com/blog/hr-automation/
