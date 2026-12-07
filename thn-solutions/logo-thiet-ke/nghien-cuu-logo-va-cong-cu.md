# Nghiên cứu: logo hay cùng hoàn cảnh THN và công cụ tạo logo trên GitHub

Ngày 25/11/2026. Ghi chú về nguồn: phần lớn là bài phân tích và bài của các studio, không phải số liệu. Đường dẫn nằm ở cuối file.

---

## 1. Điều quan trọng nhất tìm được

**Logo của các công ty AI đang giống nhau, và đó là vấn đề đã được nhiều nơi nói tới.**
- Creative Bloq có hẳn một bài hỏi vì sao logo công ty AI nào cũng giống nhau, và chê chúng nhàm, kiểu công ty, thiếu cá tính.
- Fast Company nhận xét logo tròn trừu tượng của OpenAI đã thành khuôn mẫu cho "AI nghiêm túc". Trước đó, họ cũng nhận xét các công ty AI vẽ logo theo đúng kiểu của crypto, tức các hình xoáy lục giác.

Điều này giải thích chính xác cảm giác "trông như trên mạng" của bạn. Hướng nào tôi đưa ra cũng nằm trong đúng công thức chung của ngành:

> **hình học sạch + đen/trắng + xanh dương = trông "AI đáng tin", nhưng cũng là trông giống mọi người.**

Màu **xanh dương** chính là màu "hãy tin tôi" của cả ngành. Trong brief của THN, màu này được chọn vì ý "đáng tin", nhưng chính nó kéo mọi phương án về chỗ đông người nhất.

## 2. Những bên đã thoát được khuôn mẫu, và họ làm thế nào

| Thương hiệu | Họ làm gì khác | Bài học cho THN |
|---|---|---|
| **Claude (Anthropic)** | Không dùng xanh dương. Dùng màu cam đất và một hình tỏa tia hơi lệch, nét như vẽ tay. Theo bài phân tích, đây là "chỗ trống cuối cùng": không giống ai trong ngành. | Đổi màu nhấn là cách rẻ nhất để khác biệt. |
| **Zapier** (tự động hóa, gần THN nhất) | Bỏ hình dấu sao, thay bằng **một dấu gạch dưới màu cam** đặt trong tên. Lý do họ đưa ra: nền tảng tự động hóa là thứ thực dụng, nên logo không cần phô trương. | Logo có thể **nằm trong chữ**: một ký tự riêng trong tên THN, thay vì một biểu tượng tách rời. |
| **Close Cycle** (AI tự động hóa) | Cố ý từ chối kiểu neon và mạch điện của ngành. Dùng một dấu tròn với màu đỏ rượu vang và be ấm. | Tránh màu ngành là đủ để khác biệt. |
| **IC Labs** (công nghệ tự động hóa) | Logo dựa trên các **vết cắt** hình học gợi quy trình, rồi dùng chính vết cắt đó làm họa tiết cho cả bộ nhận diện. | Thứ cần có là một **hệ thống**, không chỉ một biểu tượng. |
| **Mistral AI** | Chữ M ghép từ các sọc như điểm ảnh. | Chữ cái riêng + họa tiết riêng. |
| **Perplexity** | Một dấu sao, vừa là tia lửa vừa là cuốn sách mở. | Một ký tự quen, nhưng mang nghĩa riêng. |

**Xu hướng 2026** (Inkbot, Fast Company): bộ nhận diện linh hoạt thay vì một logo cố định, và quay lại chất người, chất ấm để đối trọng với sự tối giản lạnh.

## 3. Áp vào THN: hai điều nên cân nhắc lại trong brief

1. **Màu nhấn có cần là xanh dương không?** Đổi sang một màu ít công ty AI dùng (cam, đỏ son, vàng, xanh lá chanh) sẽ khác biệt ngay lập tức. Bất kỳ hình nào cũng sẽ bớt "trông như trên mạng". Logo cũ của THN vốn là màu **vàng**: đó có thể là một tài sản nên giữ.
2. **Biểu tượng tách rời hay chữ ký trong tên?** Cách của Zapier: logo chính là chữ THN, với **một chi tiết riêng** (một nét, một ký tự). Cách này khó trùng nhất, vì không ai khác tên là THN. Trước đây ta đã thử ghép chữ và bạn thấy xấu. Nhưng lần đó là ghép ba chữ thành một khối, khác với giữ chữ rõ ràng và chỉ thêm **một** chi tiết đặc trưng.

## 4. Công cụ tạo logo trên GitHub

### Tạo logo bằng AI ra thẳng SVG
| Công cụ | Là gì | Đánh giá |
|---|---|---|
| **LogoLoom** (`mcpware/logoloom`) | Công cụ MIT, cắm thẳng vào Claude Code. Claude hỏi về thương hiệu, tạo 6 đến 8 phương án SVG, rồi xuất bộ thương hiệu 31 file (sáng, tối, một màu, favicon, ảnh chia sẻ, file hướng dẫn). | Phần tạo hình thực chất vẫn là Claude vẽ SVG, giống cách tôi đang làm, nên sẽ không cho ý mới hơn. **Phần đóng gói bộ thương hiệu thì hữu ích**, dùng sau khi đã chốt logo. Dự án mới, chỉ một người duy trì. |
| **StarVector** (`joanrod/star-vector`) | Mô hình nghiên cứu (được nhận ở hội nghị CVPR 2025), tạo SVG từ chữ hoặc từ ảnh. | Cần máy có GPU, kết quả ở mức biểu tượng đơn giản. Hợp cho việc chuyển ảnh sang SVG hơn là tìm ý logo. |
| **OmniSVG** (`OmniSVG/OmniSVG`) | Mô hình 4B tạo SVG từ chữ hoặc từ ảnh. | Cần GPU mạnh; giấy phép mã và dữ liệu không thống nhất (dữ liệu chỉ cho phi thương mại). Không nên dùng cho logo thương mại. |
| **SVGen** (`gitcat-404/SVGen`) | Mô hình nghiên cứu tạo SVG từ chữ. | Như trên, mang tính thí nghiệm. |
| **SVG ORA Studio** | Công cụ chạy trên trình duyệt, tạo và sửa SVG bằng câu lệnh, cần khóa API Gemini hoặc OpenRouter. | Dùng thử được, nhưng chất lượng phụ thuộc mô hình phía sau. |
| **Nutlope/logocreator** | Tạo logo bằng mô hình ảnh Flux, cần khóa Together AI. | Ra ảnh thường chứ không phải vector; công dụng tương đương Midjourney. |

### Chuyển ảnh thành vector (bước nối giữa công cụ tạo ảnh và bản dựng cuối)
| Công cụ | Ghi chú |
|---|---|
| **VTracer** (`visioncortex/vtracer`) | Giấy phép MIT, xử lý được ảnh màu, có chế độ đen trắng. **Đáng dùng nhất.** |
| **Potrace** | Kinh điển, chỉ nhận ảnh đen trắng, giấy phép GPL. |
| **open-vectorizer** | Viết bằng Rust, chuyên cho logo và biểu tượng, chạy được trên trình duyệt. |

**Kết luận về công cụ:** chưa có công cụ mã nguồn mở nào trên GitHub tìm ý logo tốt hơn các công cụ tạo ảnh thương mại (Midjourney, ChatGPT, Recraft). Thứ GitHub có giá trị là **khâu sau**: VTracer chuyển ảnh bạn chọn thành vector nháp, và LogoLoom đóng gói bộ thương hiệu.

## 5. Quy trình đề xuất

1. Quyết lại hai điều ở mục 3: màu nhấn, và biểu tượng hay chữ ký trong tên.
2. Chạy bộ câu lệnh trong `cau-lenh-tao-anh-logo.md` với màu đã chốt.
3. Chọn 1 đến 5 hình, rồi dùng VTracer chuyển sang vector nháp.
4. Tôi dựng lại chính xác, làm đủ bộ như bảng Ba mắt xích.
5. Tra trùng trên WIPO (nhóm 42, 35, Việt Nam).
6. (Tùy chọn) đóng gói bộ thương hiệu bằng LogoLoom.

---

## Nguồn
- [Why do all AI company logos look the same? (Creative Bloq)](https://www.creativebloq.com/design/logos-icons/why-do-all-ai-company-logos-look-the-same)
- [The biggest brand trends coming in 2026 (Fast Company)](https://www.fastcompany.com/91462141/the-biggest-brand-trends-coming-in-2026)
- [AI boom logo trend: swirling hexagon (Fast Company)](https://www.fastcompany.com/90869029/ai-boom-logo-trend-swirling-hexagon)
- [Claude Logo Design Analysis (DesignRush)](https://www.designrush.com/best-designs/logo/claude-logo-design-the-ai-mark-built-to-look-none-of-its-rivals)
- [The Claude logo: what it means (Vectorseek)](https://vectorseek.com/logo-design/the-claude-logo-what-it-means-who-made-it-and-why-it-isnt-blue/)
- [ChatGPT Logo analysis (DesignRush)](https://www.designrush.com/best-designs/logo/chatgpt-logo)
- [Zapier's new look (Zapier)](https://zapier.com/blog/zapiers-new-look/) · [Zapier rebrand case study](https://zapier.com/blog/zapier-rebrand-case-study/)
- [Close Cycle: brand identity for AI automation (Contra)](https://contra.com/p/NBrg7ceX-close-cycle-brand-identity-for-ai-automation)
- [IC Labs: engineering clarity into a scalable brand identity (Contra)](https://contra.com/p/ZBYBPZEk-ic-labs-engineering-clarity-into-a-scalable-brand-identity)
- [AI company branding roundup (eBaqDesign)](https://www.ebaqdesign.com/blog/ai-company-branding)
- [AI and robotics branding (Dribbble Stories)](https://dribbble.com/stories/2026/10/31/ai-and-robotics-branding)
- [Logo Design Trends 2026 (Inkbot Design)](https://inkbotdesign.com/logo-design-trends/)
- [mcpware/logoloom](https://github.com/mcpware/logoloom)
- [joanrod/star-vector](https://raw.githubusercontent.com/joanrod/star-vector/main/README.md) · [StarVector paper](https://arxiv.org/abs/2312.11556)
- [OmniSVG](https://github.com/OmniSVG) · [OmniSVG on Hugging Face](https://huggingface.co/OmniSVG/OmniSVG1.1_4B)
- [SVGen paper](https://arxiv.org/html/2508.09168v1)
- [SVG ORA Studio](https://github.com/seeb4coding/SVG-ORA-Studio)
- [Nutlope/logocreator](https://github.com/Nutlope/logocreator)
- [visioncortex/vtracer](https://github.com/visioncortex/vtracer) · [vardirhq/open-vectorizer](https://github.com/vardirhq/open-vectorizer)
