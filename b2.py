# Cơ chế của key: Khi gọi list.sort(key=...), Python không so sánh trực tiếp các chuỗi thô với nhau. Thay vào đó, nó sẽ chuyển từng phần tử trong danh sách qua hàm key (hoặc hàm ẩn danh lambda) để trích xuất ra một "khóa đại diện". Sau đó, Python sẽ tiến hành so sánh và sắp xếp danh sách dựa trên giá trị của các khóa đại diện này.Tại sao Tuple (-rating, price) giải quyết được sắp xếp đa tiêu chí?Trong Python, khi so sánh hai Tuple, hệ thống sẽ so sánh từ trái qua phải (phần tử đầu tiên trước, nếu bằng nhau mới xét đến phần tử thứ hai).Bằng cách đặt -rating (thêm dấu âm) làm phần tử đầu tiên, các sản phẩm có rating cao hơn (ví dụ: 4.8 thành -4.8) sẽ trở thành nhỏ hơn khi so sánh số thực, do đó khi sắp xếp tăng dần mặc định của Python, các số âm nhỏ nhất (-4.8) sẽ lên đầu $\rightarrow$ Đạt được mục đích giảm dần theo Đánh giá.Nếu hai sản phẩm có rating bằng nhau (ví dụ cùng là 4.5 $\rightarrow$ cùng là -4.5), Python sẽ tiếp tục so sánh phần tử thứ hai trong Tuple là price. Vì price giữ nguyên giá trị dương, Python sẽ sắp xếp theo cơ chế mặc định là từ thấp đến cao theo Giá tiền.
# Hàm functools.reduce(function, iterable) hoạt động theo cơ chế "gấp/thu gọn" dữ liệu liên tục:

# Đầu tiên, nó lấy 2 phần tử đầu tiên của danh sách: phần tử thứ nhất đóng vai trò là Accumulator (biến tích lũy/cộng dồn), phần tử thứ hai là Current Value (giá trị hiện tại).

# Nó áp dụng hàm toán học (ví dụ: phép cộng) lên 2 phần tử này để tính ra một kết quả tạm thời.

# Kết quả tạm thời này ngay lập tức trở thành giá trị mới của Accumulator.

# Quá trình lặp lại: Lấy Accumulator mới cộng với phần tử tiếp theo trong danh sách cho đến khi duyệt hết toàn bộ danh sách, thu về một giá trị duy nhất (Tổng giá trị kho).

import functools
import sys

# Khởi tạo danh sách toàn cục chứa thông tin sản phẩm
product_list = [
    "P01-Tai Nghe Bluetooth-550000-4.5",
    "P02-Chuột Không Dây-250000-4.8",
    "P03-Bàn Phím Cơ-850000-4.5"
]


def display_product_labels():
    """
    Chức năng 1: Hiển thị tem nhãn sản phẩm.
    Sử dụng split('-'), str.format_map() với dictionary và Advanced F-String.
    """
    print("\n--- DANH SÁCH TEM NHÃN ---")
    
    label_template = "Mã: {ma:<10} | Tên: {ten:<20} | Giá: {gia} VND | Rating: {rating}*"

    for raw_item in product_list:
        try:
            parts = raw_item.split("-")
            
            if len(parts) < 4:
                raise IndexError(f"Thiếu trường dữ liệu cấu trúc")

            ma_sp, ten_sp, gia_raw, rating_raw = parts

            if not gia_raw.isdigit():
                raise ValueError(f"Giá tiền '{gia_raw}' chứa ký tự không phải số")
            
            gia_formatted = f"{int(gia_raw):,}"
            
            product_dict = {
                "ma": ma_sp,
                "ten": ten_sp,
                "gia": gia_formatted,
                "rating": rating_raw
            }
            
            print(label_template.format_map(product_dict))

        except IndexError:
            temporary_id = raw_item.split("-")[0] if "-" in raw_item else "Unknown"
            print(f"[LỖI] Bỏ qua sản phẩm [{temporary_id}] do sai cấu trúc dữ liệu.")
        except ValueError as ve:
            temporary_id = raw_item.split("-")[0] if "-" in raw_item else "Unknown"
            print(f"[LỖI] Bỏ qua sản phẩm [{temporary_id}] do lỗi định dạng dữ liệu: {ve}")


def smart_sort_products():
    """
    Chức năng 2: Sắp xếp sản phẩm thông minh.
    Ưu tiên Rating giảm dần, nếu bằng nhau sắp xếp theo Giá tăng dần.
    """
    global product_list
    print("\n--- SẮP XẾP SẢN PHẨM ---")

    def sort_key_extractor(item):
        """
        Hàm trích xuất khóa phục vụ tham số key trong sort.
        Trả về một Tuple (-rating, price) để sắp xếp đa tiêu chí.
        """
        try:
            parts = item.split("-")
            if len(parts) < 4:
                return (0.0, 999999999)
            
            price_str = parts[2]
            rating_str = parts[3]

            if not price_str.isdigit():
                price_cleaned = "".join([c for c in price_str if c.isdigit()])
                price = int(price_cleaned) if price_cleaned else 0
            else:
                price = int(price_str)

            rating = float(rating_str)
            
            return (-rating, price)
        except Exception:
            return (0.0, 999999999)

    product_list.sort(key=sort_key_extractor)
    print("Đã sắp xếp thành công! Cập nhật danh sách:")
    
    for index, item in enumerate(product_list, start=1):
        print(f"{index}. {item}")


def calculate_total_inventory():
    """
    Chức năng 3: Tính tổng giá trị kho hàng bằng functools.reduce.
    """
    print("\n--- TỔNG GIÁ TRỊ KHO ---")
    prices_list = []

    for item in product_list:
        try:
            parts = item.split("-")
            if len(parts) >= 3:
                price_str = parts[2]
                # Xử lý loại bỏ ký tự lạ nếu có để ép kiểu an toàn
                price_cleaned = "".join([c for c in price_str if c.isdigit()])
                if price_cleaned:
                    prices_list.append(int(price_cleaned))
        except (IndexError, ValueError):
            continue

    if not prices_list:
        print("Không có dữ liệu giá hợp lệ để tính toán.")
        return 0

    total_value = functools.reduce(lambda acc, curr: acc + curr, prices_list)
    
    print(f"Tổng giá trị các mặt hàng hiện tại là: {total_value:,} VND.")
    return total_value


def close_system():
    """
    Chức năng 4: Thoát chương trình một cách an toàn.
    """
    print("\n================================================")
    print("Hệ thống đã đóng an toàn. Tạm biệt quý khách!")
    print("================================================")
    sys.exit()


def main():
    """
    Hàm chính điều khiển menu luồng chạy hệ thống.
    """
    while True:
        print("\n============= E-COMMERCE ANALYTICS =============")
        print("1. Hiển thị tem nhãn sản phẩm (format_map & F-String)")
        print("2. Sắp xếp sản phẩm thông minh (sort key)")
        print("3. Tính tổng giá trị kho hàng (reduce)")
        print("4. Đóng hệ thống")
        print("================================================")
        
        choice = input("Chọn chức năng (1-4): ").strip()
        
        if choice == "1":
            display_product_labels()
        elif choice == "2":
            smart_sort_products()
        elif choice == "3":
            calculate_total_inventory()
        elif choice == "4":
            close_system()
        else:
            print("Lựa chọn không hợp lệ! Vui lòng nhập số từ 1 đến 4.")


if __name__ == "__main__":
    main()