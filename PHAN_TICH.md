# Phản biện mã do AI viết: thống kê chi tiêu theo nhóm lồng nhau

Môi trường chạy thử: Python 3.13, `sys.getrecursionlimit()` = 1000.
Cột "Kết quả của mã AI" lấy từ `ma_ai_goc.py` (bản gốc của AI, giữ nguyên). Cột "Sau khi sửa" lấy từ `chi_tieu_nhom.py`. Chạy `python chi_tieu_nhom.py` để in cả hai cột.

## 1. Các bộ dữ liệu thử

Kết quả đúng được dự đoán bằng tay **trước** khi chạy.

| Bộ | Dữ liệu | Hàm | Kết quả đúng | Kết quả của mã AI | Đúng / Sai | Sau khi sửa |
|---|---|---|---|---|---|---|
| 1 | `[120000, -20000]` | total_spending | 100000 | 120000 | Sai | 100000 ✓ |
| 2 | `[-50000]` | total_spending | -50000 | 0 | Sai | -50000 ✓ |
| 3 | `[120000, [45000, -45000], [[250000], -50000]]` | total_spending | 320000 | 415000 | Sai | 320000 ✓ |
| 4 | `[120000, [45000]]` | count_transactions | 2 | 3 | Sai | 2 ✓ |
| 5 | `[[]]` | count_transactions | 0 | 1 | Sai | 0 ✓ |
| 6 | `[[], 30000]` | count_transactions | 1 | 2 | Sai | 1 ✓ |
| 7 | `[120000, [45000, -45000], [[250000], -50000]]` | count_transactions | 5 | 8 | Sai | 5 ✓ |
| 8 | `[[[10000]], [20000]]` | deepest_level | 3 | 2 | Sai | 3 ✓ |
| 9 | `[[[]], []]` | deepest_level | 3 | 2 | Sai | 3 ✓ |
| 10 | `[[[[1000]]], 5000, [2000]]` | deepest_level | 4 | 2 | Sai | 4 ✓ |
| 11 | `[120000, [45000, -45000], [[250000], -50000]]` | deepest_level | 3 | 3 | Đúng (do may mắn: nhóm sâu nhất đứng cuối) | 3 ✓ |
| 12 | `[[[...[1000]...]]]` (5.000 cấp, tạo bằng `long_sau(5000, 1000)`) | total_spending | 1000 | `RecursionError` | Sai | 1000 ✓ (`total_spending_loop`) |

Ghi chú bộ 12: bản đệ quy `total_spending` dù đã sửa vẫn báo `RecursionError` với 5.000 cấp. Đây là giới hạn của cách viết đệ quy chứ không phải lỗi logic, nên sau khi sửa, phép tính tổng cho dữ liệu này dùng `total_spending_loop` (xem mục 3 và 5).

Mọi hàm đều được kiểm tra là **không sửa list đầu vào**: đoạn chạy thử so sánh "dấu vân tay" cấu trúc list trước và sau mỗi lần gọi (hàm `dau_van_tay`, viết bằng vòng lặp để chạy được cả với list 5.000 cấp). Ngoài ra, `total_spending_loop` được so với `total_spending` trên 20.000 list lồng sinh ngẫu nhiên (≤ 5 cấp, có số âm, có nhóm rỗng) và cho kết quả trùng khớp ở mọi lần.

`python kiem_tra.py` sau khi sửa: **đạt 4/4 mục** của AI.

## 2. Các lỗi tìm được

| Lỗi | Bộ dữ liệu làm lộ lỗi | Dòng lệnh gây lỗi | Nguyên nhân |
|---|---|---|---|
| 1 | 1, 2, 3 | `elif item > 0:` trong `total_spending` | Chỉ cộng số dương, nên số âm (hoàn tiền) bị bỏ qua thay vì bị trừ vào tổng. Đề nói rõ hoàn tiền "phải được trừ vào tổng". Bốn mục kiểm tra của AI không có số âm nào nên không phát hiện được. |
| 2 | 4, 5, 6, 7 | `count += 1 + count_transactions(item)` trong `count_transactions` | Phần `1 +` đếm chính **nhóm** như một giao dịch. Nhưng nhóm chỉ để sắp xếp, không phải giao dịch. Kết quả bị thừa đúng bằng số nhóm (bộ 7: 5 giao dịch + 3 nhóm = 8). Mục kiểm tra của AI dùng list không có nhóm con nên không lộ. |
| 3 | 8, 9, 10 | `deepest = deepest_level(item) + 1` trong `deepest_level` | Dùng phép **gán** nên mỗi nhóm con ghi đè kết quả của nhóm trước, và hàm trả về độ sâu của **nhóm con cuối cùng** chứ không phải sâu nhất. Cần lấy `max`. Mục kiểm tra của AI đặt nhóm sâu nhất ở cuối list nên vô tình đúng (bộ 11 cũng vậy). |
| 4 | 12 | `total += total_spending(item)` (lời gọi đệ quy; cùng vấn đề ở hai hàm còn lại) | Mỗi cấp lồng nhau thêm một tầng call stack. Python giới hạn khoảng 1.000 tầng nên dữ liệu 5.000 cấp gây `RecursionError`. Lời giải thích "xử lý được mọi độ sâu" của AI là sai. |

### Chạy tay lỗi 1

Bộ nhỏ nhất: `total_spending([-50000])`. Kết quả đúng: -50000.

| Bước | `item` | `type(item) == list`? | `item > 0`? | Hành động | `total` |
|---|---|---|---|---|---|
| 0 | — | — | — | khởi tạo | 0 |
| 1 | -50000 | Không | **Không** | bỏ qua (không cộng) | 0 |
| 2 | — | — | — | hết vòng lặp, `return total` | **0** ✗ |

Khoản hoàn tiền -50000 biến mất. Trong bộ 3, hai khoản -45000 và -50000 bị bỏ nên tổng thừa 95000: 320000 + 95000 = 415000.

### Chạy tay lỗi 2

Bộ nhỏ nhất: `count_transactions([[]])`, tức một nhóm rỗng. Kết quả đúng: 0 (không có số tiền nào).

| Lời gọi | `items` | `item` | Nhánh | Phép tính | `count` | Trả về |
|---|---|---|---|---|---|---|
| A | `[[]]` | — | — | khởi tạo | 0 | |
| A | `[[]]` | `[]` | list | gọi B = `count_transactions([])` | | |
| B | `[]` | (không có) | — | vòng lặp không chạy | 0 | 0 |
| A | `[[]]` | `[]` | list | `count += 1 + 0` | **1** | |
| A | | | | hết vòng lặp | | **1** ✗ |

Số 1 thừa ra chính là cái nhóm rỗng bị đếm như một giao dịch.

### Chạy tay lỗi 3

Bộ nhỏ nhất: `deepest_level([[[]], []])`. Kết quả đúng: 3 (list ngoài → `[[]]` → `[]`).

| Lời gọi | `items` | `item` | Phép tính | `deepest` | Trả về |
|---|---|---|---|---|---|
| A | `[[[]], []]` | — | khởi tạo | 1 | |
| A | | `[[]]` | gọi B = `deepest_level([[]])` | | |
| B | `[[]]` | — | khởi tạo | 1 | |
| B | | `[]` | gọi C = `deepest_level([])` → C không có phần tử, trả 1 | | |
| B | | | `deepest = 1 + 1` | 2 | 2 |
| A | | `[[]]` | `deepest = 2 + 1` | **3** | |
| A | | `[]` | gọi D = `deepest_level([])` → trả 1 | | |
| A | | `[]` | `deepest = 1 + 1` (**ghi đè** 3) | **2** | |
| A | | | hết vòng lặp | | **2** ✗ |

Giá trị đúng 3 đã được tính ra ở giữa chừng nhưng bị nhóm con nông hơn đứng sau ghi đè.

### Chạy tay lỗi 4 (call stack)

Với `long_sau(3, 1000)` = `[[[1000]]]`, lúc sâu nhất call stack có:

| Tầng (từ đáy) | Khung | `items` đang xử lý |
|---|---|---|
| 0 | `<module>` | gọi `total_spending(data)` |
| 1 | `total_spending` | `[[[1000]]]` (cấp 1) |
| 2 | `total_spending` | `[[1000]]` (cấp 2) |
| 3 | `total_spending` | `[1000]` (cấp 3), cộng 1000 rồi trả về |

Dữ liệu 3 cấp cần 3 khung `total_spending` chồng lên nhau. Không khung nào được giải phóng trước khi khung con trả về. Với 5.000 cấp, số khung cần là 5.000, vượt giới hạn 1.000.

### Ba câu hỏi kiểm tra cho hàm chứa lỗi

Ba câu hỏi (Lesson 01): **(1) Trường hợp cơ sở:** có đường thoát không đệ quy và nó trả về đúng không? **(2) Bài toán nhỏ hơn:** mỗi lời gọi đệ quy có nhận dữ liệu nhỏ hơn và tiến dần về trường hợp cơ sở không? **(3) Trường hợp tổng quát:** giả sử lời gọi đệ quy trả về đúng, phần ghép kết quả có cho đáp án đúng không?

| Hàm | (1) Trường hợp cơ sở | (2) Bài toán nhỏ hơn | (3) Trường hợp tổng quát |
|---|---|---|---|
| `total_spending` | **Không đạt.** Trường hợp cơ sở là list không có nhóm con, tức vòng lặp chỉ gặp số. `[]` → 0 là đúng, nhưng `[-50000]` → 0 là sai, vì nhánh số bỏ qua số âm. | **Đạt.** Gọi trên nhóm con `item`, ít hơn một cấp so với `items`, nên với dữ liệu hữu hạn sẽ tới list không có nhóm con. | **Không đạt.** Phần ghép `total += total_spending(item)` cho nhóm con thì đúng, nhưng phần cộng số ở cùng vòng lặp vẫn bỏ số âm. |
| `count_transactions` | **Đạt.** `[]` → 0. List chỉ có số → đếm đúng số phần tử. | **Đạt.** Như trên. | **Không đạt.** Giả sử `count_transactions(item)` trả đúng số giao dịch trong nhóm con, thì phải cộng đúng số đó. Mã cộng thêm `1` cho nhóm. |
| `deepest_level` | **Đạt.** List không có nhóm con → 1, đúng định nghĩa. | **Đạt.** Như trên. | **Không đạt.** Giả sử mỗi `deepest_level(item)` đúng, đáp án phải là `1 + max` qua các nhóm con. Mã lấy giá trị của nhóm con **cuối cùng**. |

Về câu (2), có một lưu ý chung cho cả ba hàm: "nhỏ hơn" đảm bảo hàm dừng **về mặt lý thuyết**, nhưng mỗi bước nhỏ hơn tốn một tầng call stack. Vì vậy trên thực tế hàm chỉ dừng đúng nếu độ sâu dữ liệu nhỏ hơn giới hạn đệ quy (lỗi 4).

## 3. Độ sâu call stack

Dữ liệu lồng d cấp cần **d tầng** khung `total_spending` (cộng thêm các khung của nơi gọi, tối thiểu là khung `<module>`, nên tổng cộng là d + 1). Độ sâu call stack chỉ phụ thuộc **số cấp lồng**, không phụ thuộc số giao dịch. Một list phẳng có 1 triệu giao dịch vẫn chỉ cần 1 tầng.

Báo `RecursionError` từ khoảng **1.000 cấp** (Python 3.13, `sys.getrecursionlimit()` = 1000, đã thử với `long_sau(d, 1)` cho d từ 900 đến 1.100):

- Gọi thẳng từ cấp module: 999 cấp chạy được, **1.000 cấp** báo lỗi (1.000 khung `total_spending` + 1 khung module > 1.000).
- Gọi qua một hàm trung gian (như `chay()` trong đoạn chạy thử): thêm 1 tầng nên **999 cấp** đã báo lỗi.
- Chạy trong IDE hoặc Jupyter còn có thêm các khung của môi trường, nên ngưỡng thấp hơn một chút. Vì vậy chỉ nên nói là "khoảng 1.000".

`count_transactions` và `deepest_level` (kể cả bản đã sửa) có cùng giới hạn này. Tăng giới hạn bằng `sys.setrecursionlimit(10000)` không phải là cách sửa đúng. Giới hạn đó tồn tại để bảo vệ chương trình, và đặt quá cao có thể làm tràn stack thật của tiến trình và sập ứng dụng mà không có thông báo lỗi Python nào.

## 4. Nhật ký giữ – sửa – loại bỏ

| Phần trong mã của AI | Quyết định (giữ / sửa / loại bỏ) | Lý do |
|---|---|---|
| Khung đệ quy chung: duyệt `for item in items`, gặp nhóm con thì gọi lại hàm | **Giữ** | Khớp với cách định nghĩa dữ liệu (phần tử là số hoặc list cùng dạng), dễ đọc. Đề yêu cầu giữ cách viết đệ quy. |
| Cách nhận biết nhóm con `type(item) == list` | **Giữ** | Đúng với đặc tả: phần tử chỉ là số nguyên hoặc list. Có thể viết `isinstance(item, list)` nhưng với dữ liệu này hai cách cho cùng kết quả, nên giữ nguyên để thay đổi tối thiểu. |
| `elif item > 0` trong total_spending | **Sửa** → `else: total += item` | Điều kiện làm mất các khoản hoàn tiền (lỗi 1). Mọi phần tử không phải list đều là số tiền và đều phải cộng, kể cả số âm. |
| `count += 1 + count_transactions(item)` | **Sửa** → `count += count_transactions(item)` | Nhóm không phải giao dịch, phần `1 +` đếm thừa mỗi nhóm một lần (lỗi 2). |
| `deepest = deepest_level(item) + 1` | **Sửa** → `deepest = max(deepest, deepest_level(item) + 1)` | Phép gán làm nhóm con sau ghi đè nhóm con trước (lỗi 3). Phải lấy lớn nhất qua mọi nhóm con. |
| Giá trị khởi tạo `deepest = 1` và `total = 0`, `count = 0` | **Giữ** | Đúng trường hợp cơ sở: list rỗng có tổng 0, 0 giao dịch, và là 1 cấp. |
| Lời giải thích "xử lý được mọi độ sâu" | **Loại bỏ** | Sai. Đệ quy trong Python báo `RecursionError` từ khoảng 1.000 cấp (lỗi 4). Thay bằng ghi chú về giới hạn, và dùng `total_spending_loop` cho dữ liệu sâu. |
| Lời giải thích "Đã kiểm tra với bốn trường hợp" | **Loại bỏ** (giữ tệp `kiem_tra.py`) | Bốn mục đều dùng dữ liệu "đẹp": không có số âm, đếm trên list không có nhóm, nhóm sâu nhất ở cuối. Đúng cả bốn mục không chứng minh được mã đúng. Bốn mục vẫn được giữ làm kiểm thử hồi quy, và được bổ sung 12 bộ ở mục 1. |

## 5. Giải pháp thứ hai

Ý tưởng: thay call stack của Python bằng một **ngăn xếp tự quản lý** (một list Python, nằm trên heap nên không bị giới hạn 1.000 tầng). Ngăn xếp chứa các nhóm chưa duyệt. Mỗi lần lấy ra một nhóm và duyệt các phần tử của nó: gặp số thì cộng vào tổng, gặp nhóm con thì đẩy nhóm đó vào ngăn xếp để duyệt sau. Phép cộng có tính giao hoán nên thứ tự duyệt khác với bản đệ quy cũng không làm thay đổi tổng. Ngăn xếp chỉ chứa **tham chiếu** tới các nhóm, nên hàm không `pop`/`append` vào list đầu vào và list đầu vào không bị sửa.

Mã giả:

```
total_spending_loop(items):
    total ← 0
    pending ← ngăn xếp rỗng; đẩy items vào pending
    trong khi pending không rỗng:
        group ← lấy phần tử trên đỉnh pending
        với mỗi item trong group:
            nếu item là list: đẩy item vào pending
            ngược lại:        total ← total + item
    trả về total
```

(Cài đặt trong `chi_tieu_nhom.py`. Đã chạy đúng với 5.000 cấp và cả 100.000 cấp.)

Ký hiệu: n là tổng số phần tử (số tiền và nhóm) ở mọi cấp, d là số cấp sâu nhất, g là số nhóm.

| Tiêu chí | total_spending (đệ quy, đã sửa) | total_spending_loop |
|---|---|---|
| Thời gian (Big-O) | O(n): mỗi phần tử được xét đúng một lần | O(n): mỗi phần tử được xét đúng một lần, mỗi nhóm được đẩy và lấy ra một lần |
| Bộ nhớ phụ (Big-O) | O(d) khung trên call stack | O(g) phần tử trong ngăn xếp trong trường hợp xấu nhất (một nhóm có rất nhiều nhóm con được đẩy cùng lúc). Với chuỗi lồng 5.000 cấp, ngăn xếp chỉ có 1 phần tử mỗi lúc. Bộ nhớ nằm trên heap nên chỉ bị giới hạn bởi RAM. |
| Độ sâu dữ liệu chịu được | Dưới khoảng 1.000 cấp (phụ thuộc `sys.getrecursionlimit()` và số khung của nơi gọi) | Không giới hạn về mặt logic, chỉ phụ thuộc RAM (đã thử 100.000 cấp) |
| Dễ đọc | Dễ hơn: cấu trúc mã giống hệt định nghĩa dữ liệu, ba hàm có cùng một khuôn | Khó hơn một chút: người đọc phải hiểu vai trò của ngăn xếp `pending` và chấp nhận thứ tự duyệt khác với thứ tự hiển thị |
| Phù hợp với dữ liệu thường / dữ liệu lỗi | Dữ liệu thường (2–3 cấp): rất phù hợp, chỉ tốn 2–3 tầng. Dữ liệu lỗi (5.000 cấp): **sập** với `RecursionError` | Dữ liệu thường: phù hợp, nhanh tương đương. Dữ liệu lỗi: **chạy đúng** |

Giải pháp chọn cho màn hình và lý do:

Chọn **`total_spending_loop`** để tính tổng chi tiêu trên màn hình. Trong thực tế dữ liệu chỉ 2–3 cấp và hai cách chạy nhanh như nhau (cùng O(n)), nên khác biệt nằm ở trường hợp xấu. Dữ liệu nhập từ ứng dụng cũ có thể lồng 5.000 cấp, và màn hình ví không được phép sập vì dữ liệu của người dùng. Bản đệ quy đã sửa vẫn được giữ trong mã làm bản tham chiếu dễ đọc và để kiểm tra chéo (đã so khớp trên 20.000 bộ ngẫu nhiên).

Lưu ý khi duyệt bản cập nhật: màn hình cần cả ba con số, nhưng `count_transactions` và `deepest_level` vẫn là đệ quy, nên với dữ liệu 5.000 cấp chúng vẫn báo `RecursionError`. Trước khi phát hành, đề nghị viết thêm bản vòng lặp cho hai hàm này theo cùng ý tưởng ngăn xếp (với `deepest_level`, đẩy cặp `(nhóm, cấp)` vào ngăn xếp). Nếu chưa kịp, ít nhất phải bắt `RecursionError` và hiển thị thông báo "dữ liệu nhóm bị lỗi" thay vì để ứng dụng dừng. Với tư cách người duyệt, mình **chưa đồng ý** đưa mã gốc của AI vào bản cập nhật tuần này. Mã đã sửa thì có thể đưa vào, kèm điều kiện trên.
