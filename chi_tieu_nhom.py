
def total_spending(items):
    total = 0
    for item in items:
        if type(item) == list:
            total += total_spending(item)
        else:
            total += item
    return total


def count_transactions(items):
    count = 0
    for item in items:
        if type(item) == list:
            count += count_transactions(item)
        else:
            count += 1
    return count


def deepest_level(items):
    deepest = 1
    for item in items:
        if type(item) == list:
            deepest = max(deepest, deepest_level(item) + 1)
    return deepest


def total_spending_loop(items):
    total = 0
    pending = [items]          
    while pending:
        group = pending.pop()
        for item in group:
            if type(item) == list:
                pending.append(item)
            else:
                total += item
    return total


def long_sau(so_cap, so_tien):
    data = [so_tien]
    for _ in range(so_cap - 1):
        data = [data]
    return data


def dau_van_tay(items):
    tokens = []
    stack = [iter(items)]
    tokens.append("[")
    while stack:
        item = next(stack[-1], StopIteration)
        if item is StopIteration:
            stack.pop()
            tokens.append("]")
        elif type(item) == list:
            tokens.append("[")
            stack.append(iter(item))
        else:
            tokens.append(item)
    return tokens

BO_THU = [
    (1, [120000, -20000], None, "total_spending", 100000),
    (2, [-50000], None, "total_spending", -50000),
    (3, [120000, [45000, -45000], [[250000], -50000]], None, "total_spending", 320000),
    (4, [120000, [45000]], None, "count_transactions", 2),
    (5, [[]], None, "count_transactions", 0),
    (6, [[], 30000], None, "count_transactions", 1),
    (7, [120000, [45000, -45000], [[250000], -50000]], None, "count_transactions", 5),
    (8, [[[10000]], [20000]], None, "deepest_level", 3),
    (9, [[[]], []], None, "deepest_level", 3),
    (10, [[[[1000]]], 5000, [2000]], None, "deepest_level", 4),
    (11, [120000, [45000, -45000], [[250000], -50000]], None, "deepest_level", 3),
    (12, long_sau(5000, 1000), "[[[...[1000]...]]] (5.000 cấp)", "total_spending", 1000,
     "total_spending_loop"),
]


def chay(ham, data):
    try:
        return ham(data)
    except RecursionError:
        return "RecursionError"


def chay_bo_thu(module, ten_cot, sau_sua=False):
    print(f"=== {ten_cot} ===")
    so_dung = 0
    for stt, data, mo_ta, ten_ham, dung, *ham_moi in BO_THU:
        if sau_sua and ham_moi:
            ten_ham = ham_moi[0]
        ham = getattr(module, ten_ham, None)
        if ham is None:
            print(f"Bộ {stt:>2}: {ten_ham} — (không có hàm này)")
            continue
        truoc = dau_van_tay(data)
        ket_qua = chay(ham, data)
        khong_sua = dau_van_tay(data) == truoc
        danh_gia = "Đúng" if ket_qua == dung else "SAI"
        so_dung += ket_qua == dung
        hien_thi = mo_ta if mo_ta else repr(data)
        print(f"Bộ {stt:>2}: {ten_ham}({hien_thi}) -> {ket_qua!r} "
              f"(đúng: {dung!r}) {danh_gia}"
              + ("" if khong_sua else "  [!] list đầu vào bị sửa"))
    print(f"Đúng {so_dung}/{len(BO_THU)} bộ")
    print()


if __name__ == "__main__":
    import sys

    spending = [120000, [45000, 30000], 15000]
    print("Tổng chi tiêu:", total_spending(spending))
    print("Số giao dịch:", count_transactions([120000, 45000, 15000]))
    print("Số cấp sâu nhất:", deepest_level([120000, [45000, [30000]]]))
    print("Tháng chưa có giao dịch:", total_spending([]))
    print()

    try:
        import ma_ai_goc
        chay_bo_thu(ma_ai_goc, "Mã gốc của AI")
    except ImportError:
        pass

    chay_bo_thu(sys.modules[__name__], "Sau khi sửa", sau_sua=True)

    print("Giới hạn đệ quy của Python:", sys.getrecursionlimit())
    for d in (998, 999, 1000, 5000):
        print(f"total_spending đệ quy, {d} cấp ->", chay(total_spending, long_sau(d, 1)))
    print("total_spending_loop, 100.000 cấp ->", total_spending_loop(long_sau(100000, 1)))
