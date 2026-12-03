# Phân tích và thiết kế: tra cứu giao dịch theo mã

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `find_transaction` | `codes`: `list[str]`, `target`: `str`, `index`: `int` (mặc định `0`) | `int`: chỉ số (từ `0`) của giao dịch khớp đầu tiên tính từ `index`; không có thì `-1` | - Bẫy 1 (`"mm2405 "`): chuẩn hóa thành `"MM2405"` và trả về `4`<br>- Bẫy 2 (mã trùng `"MM2402"`): trả về vị trí xuất hiện đầu tiên (`1`)<br>- Bẫy 3 (`codes = []`): trả về `-1`, không báo lỗi<br>- Bẫy 5 (`600` phần tử, tìm phần tử cuối): trả về `599`, không cắt list |
| `count_matches` | `codes`: `list[str]`, `target`: `str`, `index`: `int` (mặc định `0`) | `int`: số lần xuất hiện của mã khớp (sau chuẩn hóa) tính từ `index` đến cuối danh sách | - Bẫy 1 (`"mm2405 "`): chuẩn hóa thành `"MM2405"` và trả về số lần khớp<br>- Bẫy 2 (mã trùng `"MM2402"`): trả về `2`<br>- Bẫy 3 (`codes = []`): trả về `0`, không báo lỗi<br>- Bẫy 5 (`600` phần tử): đếm đúng không cắt list |
| `search_message` | `codes`: `list[str]`, `target`: `str` | `str`: thông báo tiếng Việt có số dòng tính từ `1` (ví dụ `Tìm thấy MM2403 ở dòng 3.` hoặc `Không tìm thấy giao dịch MM9999.`) | - Bẫy 1 (`"mm2405 "`): `Tìm thấy MM2405 ở dòng 5.`<br>- Bẫy 2 (`"MM2402"`): `Tìm thấy MM2402 ở dòng 2 (mã xuất hiện 2 lần, cần kiểm tra trùng).`<br>- Bẫy 3 (`codes = []`): `Không tìm thấy giao dịch <mã>.`<br>- Bẫy 4 (`target = "   "`): `Mã giao dịch trống, vui lòng nhập lại.`<br>- Bẫy 5 (`600` giao dịch): tìm đúng dòng `600` |

## 2. Ba câu hỏi kiểm tra

| Câu hỏi | `find_transaction` | `count_matches` |
|---|---|---|
| **Cơ sở** | Khi `index >= len(codes)` (hết danh sách hoặc danh sách rỗng): không còn phần tử nào để xét, trả về `-1`. | Khi `index >= len(codes)` (hết danh sách hoặc danh sách rỗng): không còn phần tử nào khớp, trả về `0`. |
| **Phần ghép** | Nếu `normalize(codes[index]) == normalize(target)` thì trả về `index` ngay; ngược lại trả về kết quả của `find_transaction(codes, target, index + 1)`. | Gọi `count_matches(codes, target, index + 1)` ở phần đuôi, rồi cộng thêm `1` nếu `normalize(codes[index]) == normalize(target)` (hoặc `0` nếu không khớp). |
| **Tiến về cơ sở** | Mỗi lời gọi đệ quy tăng `index` lên `index + 1`, tiến dần tới `len(codes)` và dừng chắc chắn. | Mỗi lời gọi đệ quy tăng `index` lên `index + 1`, tiến dần tới `len(codes)` và dừng chắc chắn. |

## 3. Cắt list và truyền vị trí

| Cách | Số phần tử bị sao chép với n giao dịch |
|---|---|
| `codes[1:]` | Ở bước thứ `k` (từ `k = 1` đến tối đa `n`), thao tác cắt tạo list mới dài `n - k` phần tử nên tổng số phần tử bị sao chép ở trường hợp xấu nhất là $(n - 1) + (n - 2) + \dots + 1 + 0 = \frac{n(n - 1)}{2}$ phần tử ($\Theta(n^2)$ phần tử được copy). |
| `index` | **0 phần tử bị sao chép** (chỉ truyền tham chiếu `codes` và tăng số nguyên `index`, không tạo list con mới). |

## 4. Chạy tay `find_transaction(["A", "B", "C"], "C")`

- **Lời gọi 1:** `index = 0` — `normalize("A") != "C"` $\rightarrow$ gọi `find_transaction(["A", "B", "C"], "C", 1)`
- **Lời gọi 2:** `index = 1` — `normalize("B") != "C"` $\rightarrow$ gọi `find_transaction(["A", "B", "C"], "C", 2)`
- **Lời gọi 3:** `index = 2` — `normalize("C") == "C"` $\rightarrow$ khớp ngay và trả về `2`
- **Quay lên ngăn xếp:**
  - Lời gọi 2 nhận `2` từ lời gọi 3 và trả về `2`
  - Lời gọi 1 nhận `2` từ lời gọi 2 và trả về `2` (kết quả cuối cùng: `2`)

## 5. Call stack khi tìm ở dòng 600; trường hợp 5.000 giao dịch

- **Call stack lúc sâu nhất khi tìm mã ở dòng 600 (chỉ số `599`):** gồm **600 khung gọi** xếp chồng từ đáy lên đỉnh:
  ```text
  | find_transaction(codes, "MM00599", index=599) |  <-- đỉnh stack (khung thứ 600, khớp và trả về 599)
  | find_transaction(codes, "MM00599", index=598) |
  | ...                                           |
  | find_transaction(codes, "MM00599", index=1)   |
  | find_transaction(codes, "MM00599", index=0)   |  <-- đáy stack (khung thứ 1)
  +-----------------------------------------------+

Nếu khách có 5.000 giao dịch: độ sâu đệ quy có thể lên tới ~5.000 khung, vượt qua giới hạn đệ quy mặc định của CPython (sys.getrecursionlimit() thường là 1000) và gây ra RecursionError: maximum recursion depth exceeded.

Cách xử lý: chuyển sang duyệt vòng lặp/tương đương hoặc phân trang/chia lô, hoặc nếu bắt buộc dùng đệ quy cho danh sách lớn thì cân nhắc cấu trúc dữ liệu/thuật toán không vượt giới hạn call stack (tăng sys.setrecursionlimit chỉ là giải pháp tình thế có rủi ro tràn stack C).

## 6. Độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| find_transaction | O(n) | O(n) |
| count_matches | O(n) | O(n) |
| search_message | O(n) | O(n) |
