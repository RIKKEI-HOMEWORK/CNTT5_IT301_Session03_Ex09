"""Tra cứu giao dịch theo mã cho tổng đài chăm sóc khách hàng ví MoMo."""


def normalize(code):
    """Có sẵn. Chuẩn hóa mã giao dịch: bỏ khoảng trắng hai đầu, đổi sang chữ in hoa."""
    return code.strip().upper()


def find_transaction(codes, target, index=0):
    """Vị trí (bắt đầu từ 0) của giao dịch đầu tiên, tính từ vị trí index, có mã bằng target sau khi chuẩn hóa; không có thì -1."""
    # Trường hợp cơ sở: đã duyệt hết danh sách (kể cả danh sách rỗng hoặc index vượt biên)
    if index >= len(codes):
        return -1

    normalized_target = normalize(target)
    if normalize(codes[index]) == normalized_target:
        return index

    # Phần ghép / bước đệ quy: tiến sang vị trí kế tiếp (index + 1) mà không cắt list
    return find_transaction(codes, normalized_target, index + 1)


def count_matches(codes, target, index=0):
    """Số giao dịch, tính từ vị trí index, có mã bằng target sau khi chuẩn hóa."""
    # Trường hợp cơ sở: hết phạm vi hợp lệ của danh sách thì không còn giao dịch khớp nào
    if index >= len(codes):
        return 0

    normalized_target = normalize(target)
    matched_here = 1 if normalize(codes[index]) == normalized_target else 0

    # Phần ghép: cộng kết quả khớp tại vị trí hiện tại với số lượng khớp ở phần còn lại
    return matched_here + count_matches(codes, normalized_target, index + 1)


def search_message(codes, target):
    """Thông báo cho nhân viên tổng đài."""
    cleaned_target = normalize(target)
    if not cleaned_target:
        return "Mã giao dịch trống, vui lòng nhập lại."

    found_pos = find_transaction(codes, cleaned_target, 0)
    if found_pos == -1:
        return f"Không tìm thấy giao dịch {cleaned_target}."

    line_number = found_pos + 1
    total_found = count_matches(codes, cleaned_target, found_pos)
    if total_found > 1:
        return f"Tìm thấy {cleaned_target} ở dòng {line_number} (mã xuất hiện {total_found} lần, cần kiểm tra trùng)."

    return f"Tìm thấy {cleaned_target} ở dòng {line_number}."


if __name__ == "__main__":
    codes = ["MM2401", " mm2402", "MM2403 ", "MM2402", "MM2405"]
    print(search_message(codes, "MM2403"))
    print(search_message(codes, "mm2405 "))
    print(search_message(codes, "MM2402"))
    print(search_message(codes, "MM9999"))
    print(search_message([], "MM2401"))
    print(search_message(codes, "   "))