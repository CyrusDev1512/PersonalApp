# Bộ câu lệnh tạo ảnh logo THN Solutions

Mục đích: dùng công cụ tạo ảnh để **tìm ý** thật nhanh, mỗi lượt ra hàng chục hình. Bạn chọn bằng mắt, gửi ảnh lại, tôi dựng thành logo vector chuẩn rồi tra trùng nhãn hiệu.

Câu lệnh viết bằng tiếng Anh vì các công cụ hiểu tiếng Anh chính xác hơn. Bạn chỉ cần copy nguyên khối.

---

## Chọn màu trước khi dùng

Màu đã chốt là **cam tín hiệu**, các câu lệnh dưới đây đã điền sẵn. Muốn thử màu khác thì tìm và thay `signal orange #FF5A1F` bằng một dòng trong bảng:

| Màu | Thay bằng |
|---|---|
| Vàng THN | `bright lemon yellow #F3E600` |
| Cam tín hiệu | `signal orange #FF5A1F` |
| Đỏ son | `vermilion red #E23D28` |
| Xanh chanh | `lime green #8FD400` |
| Xanh dương (cũ) | `electric blue #2B55FF` |

Bạn cũng có thể chạy cùng một hướng với hai màu khác nhau để so.

## Cách dùng

**Midjourney:** dán nguyên câu lệnh vào ô `/imagine`. Các tham số cuối câu đã có sẵn:
- `--style raw`: bớt tự "làm đẹp" kiểu Midjourney.
- `--chaos 25`: bốn ảnh mỗi lượt sẽ khác nhau rõ hơn.
- `--no ...`: chặn các thứ bạn đã loại.

Thấy ảnh nào gần đúng thì bấm **V (Vary)** trên ảnh đó để ra thêm biến thể.

**ChatGPT (tạo ảnh) hoặc Gemini:**
1. Dán khối **A. BRIEF CHUNG** trước.
2. Sau đó dán từng hướng ở mục B, kèm câu: `Show 9 variations in a 3x3 grid on white.`

Mỗi lượt sẽ ra một bảng 9 hình để so cho nhanh.

---

## A. BRIEF CHUNG (dán trước với ChatGPT/Gemini)

```
I am designing a logo symbol for THN Solutions, a small Vietnamese company that builds AI systems which actually run a business's daily operations, so clients need fewer people and spend less money. The brand should feel trustworthy, technically sharp and young, never corporate-stiff.

Rules for every image:
- A symbol only, no letters, no text, no wordmark.
- Flat vector logo, solid shapes, black on white plus exactly ONE vivid accent color (signal orange #FF5A1F #2B55FF).
- Angular, precise geometry built on a clear construction, like a mark made by a top identity studio. It must have real internal structure, not a single stroke or a basic shape.
- Must stay readable at 16 pixels and when printed in one color on a contract.
- The meaning must be felt from the form itself, without needing a story to explain it.

Never use: hexagons, honeycomb, chain links, blockchain cubes, coins, shields, globes, lightbulbs, brains, robots, circuit-board traces, neural-network dots and lines, infinity loops, swooshes, mountains, sea waves, dragons, bank or insurance imagery, crypto aesthetics, gradients, 3D renders, mockups.
```

---

## B. CÁC HƯỚNG (mỗi hướng một câu lệnh)

Mỗi hướng là một cách khác nhau để nói "AI làm thay, bớt người, bớt tiền" bằng hình dáng. Câu tiếng Việt in nghiêng chỉ để bạn hiểu ý của hướng, không cần dán.

### 1. Đòn bẩy
*Một khối xanh nhỏ nâng được khối đen lớn hơn nhiều: làm được nhiều với ít.*
```
abstract logo symbol, a precise geometric lever: a small signal orange #FF5A1F block effortlessly lifting a much larger black block on a fulcrum, reduced to pure angular shapes, balanced and calm, flat vector, black and white with one signal orange #FF5A1F accent, centered on white, minimal identity design --style raw --chaos 25 --no text, letters, gradient, 3d, hexagon, chain, coin, shield, brain, robot, circuit
```

### 2. Viên đá khóa vòm
*Vòm đứng vững nhờ viên đá khóa xanh ở đỉnh: AI là mảnh then chốt giữ cả hệ thống.*
```
abstract logo symbol, an angular arch built from precise black stone blocks held together by a single signal orange #FF5A1F keystone at the top, geometric and architectural, solid and trustworthy but modern, flat vector, black and white with one signal orange #FF5A1F accent, centered on white --style raw --chaos 25 --no text, letters, gradient, 3d, hexagon, chain, coin, shield, building, bank, columns
```

### 3. Đường tắt
*Một lối đi vòng vèo bị cắt ngang bởi một đường xanh thẳng: rút ngắn quy trình.*
```
abstract logo symbol, a compact angular maze-like path in black, cut straight through by one bold signal orange #FF5A1F line that takes the shortest route, precise geometric construction, flat vector, black and white with one signal orange #FF5A1F accent, centered on white, minimal identity design --style raw --chaos 25 --no text, letters, gradient, 3d, hexagon, arrow, circuit, chain, coin
```

### 4. Tự vận hành
*Một cơ cấu khép kín tự chạy, một mảnh xanh là phần đang đẩy cả vòng quay.*
```
abstract logo symbol, a closed geometric mechanism made of interlocking angular segments that looks like it runs by itself, one segment in signal orange #FF5A1F drives the motion, precise and engineered, flat vector, black and white with one signal orange #FF5A1F accent, centered on white --style raw --chaos 25 --no text, letters, gradient, 3d, gear, cog, hexagon, chain, infinity, circuit
```

### 5. Nén gọn
*Nhiều dải đen rời rạc đi vào, ra một khối xanh gọn gàng.*
```
abstract logo symbol, several parallel black bars converging and compressing into one solid signal orange #FF5A1F block, angular and precise, the feeling of complexity made simple, flat vector, black and white with one signal orange #FF5A1F accent, centered on white, minimal identity design --style raw --chaos 25 --no text, letters, gradient, 3d, funnel, arrow, hexagon, circuit, chain
```

### 6. Bàn giao
*Một khối đen trao việc sang khối xanh, hai mảnh khớp vào nhau chính xác.*
```
abstract logo symbol, two precise angular shapes, one black and one signal orange #FF5A1F, interlocking perfectly like a handover where the blue piece takes over the motion, geometric joinery, flat vector, black and white with one signal orange #FF5A1F accent, centered on white --style raw --chaos 25 --no text, letters, hands, gradient, 3d, hexagon, chain, puzzle piece, handshake
```

### 7. Khung có lõi
*Một khung đen chắc chắn, bên trong có một phần xanh táo bạo phá ra ngoài khung.*
```
abstract logo symbol, a solid angular black frame with real internal structure, and one bold signal orange #FF5A1F element breaking out of the frame at a precise angle, strong and confident, flat vector, black and white with one signal orange #FF5A1F accent, centered on white, minimal identity design --style raw --chaos 25 --no text, letters, gradient, 3d, hexagon, cube, shield, chain, arrow
```

### 8. Chữ T dựng hình
*Chữ T (Tân) dựng từ các mảnh hình học, nhìn như biểu tượng chứ không như chữ.*
```
abstract monogram symbol built from the letter T, constructed from precise angular geometric pieces so it reads first as a symbol and only second as a letter, one piece in signal orange #FF5A1F, studio-grade construction, flat vector, black and white with one signal orange #FF5A1F accent, centered on white --style raw --chaos 25 --no text, words, gradient, 3d, hexagon, chain, shield, cross, church
```

### 9. Đánh dấu hoàn thành
*Dấu "đã xong" làm từ hình học, không phải dấu tích thường thấy.*
```
abstract logo symbol expressing "task completed automatically", built from precise angular geometric blocks rather than a usual checkmark, one block in signal orange #FF5A1F, confident and calm, flat vector, black and white with one signal orange #FF5A1F accent, centered on white --style raw --chaos 25 --no text, letters, simple checkmark, tick, gradient, 3d, hexagon, chain, shield
```

### 10. Thả tự do
*Không gợi ý trước hình gì, để công cụ tự đề xuất từ brief.*
```
an original abstract logo symbol for an AI company that runs business operations so clients need fewer people and less money, trustworthy, technically sharp and young, angular precise geometry with real internal structure, one bold element, flat vector, black and white with one signal orange #FF5A1F accent, centered on white, award-winning identity design --style raw --chaos 50 --no text, letters, gradient, 3d, hexagon, honeycomb, chain, coin, shield, globe, lightbulb, brain, robot, circuit, neural network, infinity, swoosh, mountain, wave
```

---

## C. Khi chọn hình, kiểm 4 điều

1. **Thu nhỏ còn đọc được không?** Thu nhỏ ảnh còn cỡ đầu ngón tay. Nếu hình nát hoặc chỉ còn một đốm thì bỏ.
2. **In một màu đen có còn đẹp không?** Tưởng tượng hình đó in mờ trên hợp đồng.
3. **Có phải giải thích mới hiểu không?** Nếu phải giải thích thì là kể chuyện, bỏ.
4. **Có giống logo quen nào không?** Nếu bạn thấy quen thì nhiều khả năng đã có người dùng.

Ảnh từ công cụ không cần đẹp hoàn hảo. Chỉ cần **ý và dáng** đúng, phần hoàn thiện tôi sẽ dựng lại.

## D. Gửi lại cho tôi

Chụp màn hình 1 đến 5 hình bạn thích nhất, kèm vài chữ nói thích điểm gì ("thích cái khối xanh phá khung", "thích dáng tổng thể"…). Tôi sẽ:
1. dựng lại thành logo vector chuẩn, đủ bộ như bảng Ba mắt xích;
2. đổi những chỗ dễ trùng để hình thành của riêng THN;
3. tra trùng trên WIPO cho nhóm 42 và 35 tại Việt Nam.

**Lưu ý bản quyền:** ảnh do công cụ tạo ra chỉ dùng làm ý tưởng. Logo cuối cùng sẽ được dựng lại từ đầu, nên THN có hình gốc của riêng mình để đăng ký.
