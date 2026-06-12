import logging

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

def show_devices(devices_list):
    logger.debug(f"Đang truy vấn danh sách gồm {len(devices_list)} thiết bị.")
    
    if not devices_list:
        print("\nHệ thống hiện chưa có thiết bị giám sát nào!")
        return

    print("=" * 85)
    print(f"{'MÃ THIẾT BỊ':<12} | {'VỊ TRÍ PHÂN XƯỞNG':<25} | {'CHỈ SỐ CŨ':>12} | {'CHỈ SỐ MỚI':>12} | {'TRẠNG THÁI':<12}")
    print("-" * 85)
    
    for dev in devices_list:
        print(f"{dev['id']:<12} | {dev['location']:<25} | {dev['old_index']:>12,.1f} | {dev['new_index']:>12,.1f} | {dev['status']:<12}")
    print("=" * 85)

def update_indices(devices_list):
    logger.debug("Bắt đầu quy trình check-in số liệu thiết bị.")
    
    device_id = input("Nhập mã thiết bị cần cập nhật chỉ số: ").strip()
    
    target_device = None
    for dev in devices_list:
        if dev['id'].upper() == device_id.upper():
            target_device = dev
            break
            
    if not target_device:
        print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!\n")
        return

    while True:
        try:
            old_input = input("Nhập chỉ số cũ: ").strip()
            new_input = input("Nhập chỉ số mới: ").strip()
            
            old_idx = float(old_input)
            new_idx = float(new_input)
            
            if old_idx < 0 or new_idx < 0:
                print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
                continue
                
            if new_idx < old_idx:
                print("[Lỗi] (ERR-E02): Số liệu lỗi! Chỉ số mới không được nhỏ hơn chỉ số cũ!")
                continue
                
            target_device['old_index'] = old_idx
            target_device['new_index'] = new_idx
            
            logger.info(f"[Thành công]: Đã check-in số liệu cho thiết bị {target_device['id']}.")
            print(f"[Thành công]: Cập nhật số liệu cho thiết bị {target_device['id']} hoàn tất.\n")
            break
            
        except ValueError:
            logger.error("[Lỗi]: Kỹ thuật viên nhập sai định dạng số tại ô chỉ số điện.")
            print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")

def trigger_overload_alert(devices_list):
    logger.debug("Bắt đầu quy trình kiểm duyệt kích hoạt trạng thái cảnh báo.")
    device_id = input("Nhập mã thiết bị cần duyệt cảnh báo: ").strip()
    
    target_device = None
    for dev in devices_list:
        if dev['id'].upper() == device_id.upper():
            target_device = dev
            break
            
    if not target_device:
        print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!\n")
        return
        
    if target_device['status'] == 'Overload':
        print("[Lỗi] (ERR-E04): Thao tác bị hủy! Thiết bị này đã được kích hoạt trạng thái OVERLOAD từ trước!\n")
        return
        
    consumption = target_device['new_index'] - target_device['old_index']
    
    if consumption > 5000:
        target_device['status'] = 'Overload'
        logger.warning(f"[Cảnh báo]: Thiết bị {target_device['id']} đã vượt ngưỡng tiêu thụ an toàn, chuyển sang OVERLOAD!")
        print(f"[Thành công]: Thiết bị {target_device['id']} đã được chuyển sang trạng thái OVERLOAD.\n")
    else:
        print(f"[Thông báo]: Thiết bị {target_device['id']} tiêu thụ {consumption:.1f} kWh (Dưới ngưỡng 5,000 kWh). Không kích hoạt cảnh báo.\n")

def calculate_energy_financials(devices_list):
    logger.debug(f"Đang tính toán chi phí năng lượng cho {len(devices_list)} thiết bị.")
    
    if not devices_list:
        return (0.0, 0.0, 0.0)
        
    total_kwh = 0.0
    base_rate = 3000
    
    for dev in devices_list:
        total_kwh += (dev['new_index'] - dev['old_index'])
        
    if total_kwh >= 50000:
        discount_percentage = 3.0
    else:
        discount_percentage = 0.0
        
    total_cost_before_discount = total_kwh * base_rate
    total_discount_amount = total_cost_before_discount * (discount_percentage / 100)
    total_cost_after_discount = total_cost_before_discount - total_discount_amount
    
    return (total_kwh, discount_percentage, total_cost_after_discount)

def main():
    devices = [
        {'id': 'M01', 'location': 'Mechanical Shop A', 'old_index': 1200.0, 'new_index': 4500.0, 'status': 'Normal'},
        {'id': 'M02', 'location': 'Assembly Line B', 'old_index': 2300.0, 'new_index': 8500.0, 'status': 'Overload'}
    ]
    
    while True:
        print("====== SMART ENERGY MONITOR SYSTEM ======")
        print("1. Xem danh sách thiết bị giám sát hiện có")
        print("2. Cập nhật chỉ số điện tiêu thụ (Check-in)")
        print("3. Kích hoạt trạng thái cảnh báo quá tải")
        print("4. Tính tổng lượng điện & Chi phí năng lượng")
        print("5. Thoát chương trình")
        print("=========================================")
        
        try:
            choice_input = input("Nhập lựa chọn của bạn (1-5): ").strip()
            choice = int(choice_input)
            
            match choice:
                case 1:
                    show_devices(devices)
                case 2:
                    update_indices(devices)
                case 3:
                    trigger_overload_alert(devices)
                case 4:
                    total_kwh, discount, final_price = calculate_energy_financials(devices)
                    print("\n" + "-"*50)
                    print(f"Tổng lượng điện tiêu thụ: {total_kwh:,.1f} kWh")
                    print(f"Tỷ lệ chiết khấu áp dụng: {discount}%")
                    print(f"Tổng tiền điện thanh toán: {final_price:,.0f} VND")
                    print("-" * 50 + "\n")
                case 5:
                    print("\nCảm ơn bạn đã sử dụng Smart Energy Monitor. Tạm biệt!")
                    break
                case _:
                    print("[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!\n")
                
        except ValueError:
            logger.error("[Lỗi]: Kỹ thuật viên nhập sai định dạng số tại menu điều phối chính.")
            print("[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!\n")

if __name__ == "__main__":
    main()